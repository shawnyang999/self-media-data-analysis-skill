#!/usr/bin/env python3
"""
小红书浏览器自动化核心脚本
通过 Playwright 隔离浏览器执行所有小红书操作

使用方法：
  python xhs_browser.py --action nurture --day 1 --keywords "减肥,健身"
  python xhs_browser.py --action publish --title "标题" --content "内容" --images "img1.jpg,img2.jpg"
  python xhs_browser.py --action interact --duration 30
  python xhs_browser.py --action keywords --query "减肥"
  python xhs_browser.py --action analyze --query "减肥" --count 20
  python xhs_browser.py --action check-status

依赖：pip install playwright && playwright install chromium
"""

import argparse
import asyncio
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path

# ============================================================
# 配置
# ============================================================

XHS_URL = "https://www.xiaohongshu.com"
PROFILE_BASE = os.path.expanduser("~/.xhs-operator")
DEFAULT_VIEWPORT = {"width": 390, "height": 844}
USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/17.4 Mobile/15E148 Safari/604.1"
)

# 操作间隔范围（秒）
DELAY_SHORT = (1, 3)
DELAY_MEDIUM = (3, 6)
DELAY_LONG = (5, 10)
DELAY_READ = (15, 60)  # 阅读笔记的停留时间


def random_delay(range_tuple):
    """随机延迟，模拟真人行为"""
    delay = random.uniform(range_tuple[0], range_tuple[1])
    time.sleep(delay)
    return delay


def human_type_delay():
    """模拟真人打字速度的延迟"""
    return random.uniform(0.08, 0.25)


# ============================================================
# 评论模板库
# ============================================================

COMMENT_TEMPLATES = {
    "干货": [
        "太有用了，收藏了慢慢看",
        "说得太对了，受教了",
        "一直在找这方面的内容，终于看到了",
        "好详细啊，感谢分享",
        "之前一直没搞明白这个，看完豁然开朗",
        "干货满满，赞一个",
        "这个总结太到位了",
    ],
    "分享": [
        "好棒！羡慕了",
        "太厉害了吧",
        "请问怎么做到的呀",
        "这也太好看了",
        "跟着学起来",
        "好喜欢你的分享",
    ],
    "生活": [
        "好有生活感",
        "这个拍得好好看",
        "日子过得真精致",
        "太治愈了",
        "好羡慕这样的生活",
    ],
    "通用": [
        "谢谢分享",
        "学到了",
        "马了慢慢看",
        "真的很实用",
        "太赞了吧",
    ],
}


def get_random_comment(category="通用"):
    """获取随机评论"""
    templates = COMMENT_TEMPLATES.get(category, COMMENT_TEMPLATES["通用"])
    return random.choice(templates)


# ============================================================
# 浏览器管理
# ============================================================

async def launch_browser(account_id="default", headless=False):
    """
    启动隔离浏览器
    
    参数：
        account_id: 账号标识，用于区分不同账号的浏览器 profile
        headless: 是否无头模式（建议 False）
    
    返回：
        (browser, context, page) 元组
    """
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("错误：需要安装 playwright")
        print("运行：pip install playwright && playwright install chromium")
        sys.exit(1)

    profile_dir = os.path.join(PROFILE_BASE, f"browser-profile-{account_id}")
    os.makedirs(profile_dir, exist_ok=True)

    pw = await async_playwright().start()
    
    # 使用持久化上下文，保持登录状态
    context = await pw.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=headless,
        viewport=DEFAULT_VIEWPORT,
        user_agent=USER_AGENT,
        locale="zh-CN",
        timezone_id="Asia/Shanghai",
        # 反检测配置
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-features=IsolateOrigins,site-per-process",
        ],
    )

    # 移除 webdriver 标识
    page = context.pages[0] if context.pages else await context.new_page()
    await page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined,
        });
    """)

    return pw, context, page


async def close_browser(pw, context):
    """安全关闭浏览器"""
    await context.close()
    await pw.stop()


# ============================================================
# 导航与登录
# ============================================================

async def navigate_to_xhs(page):
    """导航到小红书首页"""
    await page.goto(XHS_URL, wait_until="networkidle", timeout=30000)
    random_delay(DELAY_MEDIUM)
    return True


async def check_login_status(page):
    """检查是否已登录"""
    try:
        # 检查是否存在登录态的标识元素
        # 这些选择器需要根据实际页面结构调整
        login_indicator = await page.query_selector('[class*="user-avatar"], [class*="sidebar-user"]')
        if login_indicator:
            return True
        
        # 检查是否在登录页面
        login_page = await page.query_selector('[class*="login"], [class*="sign-in"]')
        if login_page:
            return False
        
        return True  # 默认假设已登录
    except Exception:
        return False


async def wait_for_manual_login(page):
    """等待用户手动登录"""
    print("\n" + "=" * 50)
    print("请在浏览器中手动登录小红书账号")
    print("（扫码或手机验证码登录）")
    print("登录成功后按 Enter 继续...")
    print("=" * 50 + "\n")
    
    input()  # 等待用户确认
    random_delay(DELAY_MEDIUM)
    
    if await check_login_status(page):
        print("✅ 登录成功！")
        return True
    else:
        print("❌ 似乎还未登录，请重试")
        return False


# ============================================================
# 核心操作：模拟真人浏览
# ============================================================

async def simulate_scroll(page, duration_seconds=30):
    """
    模拟真人滚动浏览行为
    
    包括：变速滚动、偶尔停顿、随机方向
    """
    start_time = time.time()
    
    while time.time() - start_time < duration_seconds:
        # 随机滚动距离
        scroll_distance = random.randint(200, 600)
        
        # 偶尔向上滚动（10%概率）
        if random.random() < 0.1:
            scroll_distance = -random.randint(100, 300)
        
        await page.evaluate(f"window.scrollBy(0, {scroll_distance})")
        
        # 变速延迟
        if random.random() < 0.2:
            # 20% 概率长时间停顿（像在认真看）
            random_delay((3, 8))
        else:
            random_delay((0.5, 2))
    
    return True


async def browse_note(page, note_element):
    """
    浏览一篇笔记
    
    模拟：点击进入 → 阅读 → 可能互动 → 返回
    """
    try:
        # 点击笔记（带随机偏移）
        box = await note_element.bounding_box()
        if box:
            x = box["x"] + box["width"] / 2 + random.randint(-20, 20)
            y = box["y"] + box["height"] / 2 + random.randint(-10, 10)
            await page.mouse.click(x, y)
        else:
            await note_element.click()
        
        random_delay(DELAY_MEDIUM)
        
        # 模拟阅读：滚动浏览内容
        read_time = random.randint(15, 60)
        await simulate_scroll(page, read_time)
        
        return True
    except Exception as e:
        print(f"浏览笔记出错: {e}")
        return False


# ============================================================
# 养号操作
# ============================================================

async def nurture_session(page, keywords, session_minutes=30):
    """
    执行一次养号会话
    
    参数：
        page: Playwright page 对象
        keywords: 搜索关键词列表
        session_minutes: 会话时长（分钟）
    
    返回：
        会话统计数据
    """
    stats = {
        "notes_viewed": 0,
        "likes": 0,
        "bookmarks": 0,
        "comments": 0,
        "follows": 0,
        "duration_minutes": session_minutes,
        "keywords_searched": [],
    }
    
    start_time = time.time()
    keyword = random.choice(keywords)
    stats["keywords_searched"].append(keyword)
    
    print(f"🔍 搜索关键词: {keyword}")
    
    # 导航到搜索页
    try:
        # 点击搜索框
        search_box = await page.query_selector('[class*="search"], input[placeholder*="搜索"]')
        if search_box:
            await search_box.click()
            random_delay(DELAY_SHORT)
            
            # 输入关键词（模拟逐字输入）
            for char in keyword:
                await page.keyboard.type(char, delay=human_type_delay() * 1000)
            
            random_delay(DELAY_SHORT)
            await page.keyboard.press("Enter")
            random_delay(DELAY_MEDIUM)
    except Exception as e:
        print(f"搜索操作出错: {e}")
    
    # 浏览搜索结果
    while (time.time() - start_time) < session_minutes * 60:
        try:
            # 获取笔记列表
            notes = await page.query_selector_all('[class*="note-item"], [class*="feeds-container"] > div')
            
            if not notes:
                print("未找到笔记列表，继续滚动...")
                await simulate_scroll(page, 10)
                continue
            
            # 随机选择一篇浏览
            note = random.choice(notes[:10])  # 只从前10篇中选
            
            if await browse_note(page, note):
                stats["notes_viewed"] += 1
                
                # 随机决定是否互动
                if random.random() < 0.15:  # 15% 概率点赞
                    try:
                        like_btn = await page.query_selector('[class*="like"], [class*="zan"]')
                        if like_btn:
                            await like_btn.click()
                            stats["likes"] += 1
                            print(f"  👍 点赞 (累计 {stats['likes']})")
                            random_delay(DELAY_SHORT)
                    except Exception:
                        pass
                
                if random.random() < 0.08:  # 8% 概率收藏
                    try:
                        bookmark_btn = await page.query_selector('[class*="collect"], [class*="bookmark"]')
                        if bookmark_btn:
                            await bookmark_btn.click()
                            stats["bookmarks"] += 1
                            print(f"  ⭐ 收藏 (累计 {stats['bookmarks']})")
                            random_delay(DELAY_SHORT)
                    except Exception:
                        pass
                
                if random.random() < 0.05:  # 5% 概率评论
                    comment = get_random_comment()
                    try:
                        comment_box = await page.query_selector('[class*="comment-input"], textarea')
                        if comment_box:
                            await comment_box.click()
                            random_delay(DELAY_SHORT)
                            for char in comment:
                                await page.keyboard.type(char, delay=human_type_delay() * 1000)
                            random_delay(DELAY_SHORT)
                            # 发送评论
                            send_btn = await page.query_selector('[class*="submit"], [class*="send"]')
                            if send_btn:
                                await send_btn.click()
                                stats["comments"] += 1
                                print(f"  💬 评论: {comment} (累计 {stats['comments']})")
                                random_delay(DELAY_MEDIUM)
                    except Exception:
                        pass
                
                if random.random() < 0.05:  # 5% 概率关注
                    try:
                        follow_btn = await page.query_selector('[class*="follow"]:not([class*="following"])')
                        if follow_btn:
                            await follow_btn.click()
                            stats["follows"] += 1
                            print(f"  ➕ 关注 (累计 {stats['follows']})")
                            random_delay(DELAY_MEDIUM)
                    except Exception:
                        pass
            
            # 返回列表页
            await page.go_back()
            random_delay(DELAY_MEDIUM)
            
        except Exception as e:
            print(f"操作出错: {e}")
            random_delay(DELAY_LONG)
    
    print(f"\n📊 本次会话统计:")
    print(f"   浏览笔记: {stats['notes_viewed']} 篇")
    print(f"   点赞: {stats['likes']} 次")
    print(f"   收藏: {stats['bookmarks']} 次")
    print(f"   评论: {stats['comments']} 条")
    print(f"   关注: {stats['follows']} 个")
    
    return stats


async def check_discovery_relevance(page, industry_keywords):
    """
    检查发现页推荐的行业相关度
    用于判断养号是否成功
    
    返回：相关笔记数/总笔记数
    """
    await navigate_to_xhs(page)
    random_delay(DELAY_MEDIUM)
    
    # 获取发现页前10篇笔记
    notes = await page.query_selector_all('[class*="note-item"], [class*="feeds-container"] > div')
    
    total = min(len(notes), 10)
    relevant = 0
    
    for note in notes[:total]:
        try:
            text = await note.inner_text()
            text_lower = text.lower()
            
            for keyword in industry_keywords:
                if keyword.lower() in text_lower:
                    relevant += 1
                    break
        except Exception:
            pass
    
    print(f"\n🎯 发现页行业相关度: {relevant}/{total}")
    print(f"   {'✅ 垂直标签已建立' if relevant >= 3 else '❌ 继续养号'}")
    
    return relevant, total


# ============================================================
# 关键词采集
# ============================================================

async def collect_keywords(page, core_keyword):
    """
    采集关键词（系统默认 + 热搜 + 联想词）
    
    返回：关键词数据字典
    """
    result = {
        "core_keyword": core_keyword,
        "timestamp": datetime.now().isoformat(),
        "default_suggestions": [],
        "trending": [],
        "autocomplete": [],
    }
    
    # 1. 采集系统默认推荐词
    print("📋 采集系统默认推荐词...")
    try:
        search_box = await page.query_selector('[class*="search"], input[placeholder*="搜索"]')
        if search_box:
            await search_box.click()
            random_delay(DELAY_MEDIUM)
            
            # 抓取推荐词条
            suggestions = await page.query_selector_all('[class*="suggest"], [class*="recommend"] a')
            for s in suggestions:
                text = await s.inner_text()
                if text.strip():
                    result["default_suggestions"].append(text.strip())
            
            print(f"   找到 {len(result['default_suggestions'])} 个默认推荐词")
    except Exception as e:
        print(f"   采集默认词出错: {e}")
    
    # 2. 采集热搜词
    print("🔥 采集热搜词...")
    try:
        trending_items = await page.query_selector_all('[class*="trending"], [class*="hot-search"] li')
        for item in trending_items:
            text = await item.inner_text()
            if text.strip():
                result["trending"].append(text.strip())
        
        print(f"   找到 {len(result['trending'])} 个热搜词")
    except Exception as e:
        print(f"   采集热搜词出错: {e}")
    
    # 3. 采集联想关键词
    print(f"🔍 采集联想关键词 (核心词: {core_keyword})...")
    try:
        search_input = await page.query_selector('input[class*="search"], input[placeholder*="搜索"]')
        if search_input:
            await search_input.fill("")
            random_delay(DELAY_SHORT)
            
            for char in core_keyword:
                await page.keyboard.type(char, delay=human_type_delay() * 1000)
            
            random_delay(DELAY_MEDIUM)
            
            # 抓取下拉联想词
            autocomplete_items = await page.query_selector_all(
                '[class*="suggest-item"], [class*="autocomplete"] li, [class*="search-result"] a'
            )
            for item in autocomplete_items:
                text = await item.inner_text()
                if text.strip() and text.strip() != core_keyword:
                    result["autocomplete"].append(text.strip())
            
            print(f"   找到 {len(result['autocomplete'])} 个联想词")
    except Exception as e:
        print(f"   采集联想词出错: {e}")
    
    return result


# ============================================================
# 竞品分析
# ============================================================

async def analyze_competitors(page, keyword, count=20):
    """
    分析竞品爆款笔记
    
    参数：
        page: Playwright page
        keyword: 搜索关键词
        count: 要分析的笔记数量
    
    返回：竞品分析数据
    """
    result = {
        "keyword": keyword,
        "timestamp": datetime.now().isoformat(),
        "notes": [],
    }
    
    print(f"🔎 搜索竞品: {keyword}")
    
    # 搜索关键词
    try:
        search_box = await page.query_selector('[class*="search"], input[placeholder*="搜索"]')
        if search_box:
            await search_box.click()
            random_delay(DELAY_SHORT)
            await search_box.fill("")
            for char in keyword:
                await page.keyboard.type(char, delay=human_type_delay() * 1000)
            random_delay(DELAY_SHORT)
            await page.keyboard.press("Enter")
            random_delay(DELAY_LONG)
    except Exception as e:
        print(f"搜索出错: {e}")
        return result
    
    # 浏览搜索结果并采集数据
    analyzed = 0
    while analyzed < count:
        try:
            notes = await page.query_selector_all('[class*="note-item"]')
            
            for note in notes:
                if analyzed >= count:
                    break
                
                try:
                    note_data = {
                        "index": analyzed + 1,
                        "title": "",
                        "likes": "",
                        "author": "",
                        "tags": [],
                    }
                    
                    # 提取标题
                    title_el = await note.query_selector('[class*="title"], [class*="desc"]')
                    if title_el:
                        note_data["title"] = await title_el.inner_text()
                    
                    # 提取互动数据
                    likes_el = await note.query_selector('[class*="like-count"], [class*="count"]')
                    if likes_el:
                        note_data["likes"] = await likes_el.inner_text()
                    
                    # 提取作者
                    author_el = await note.query_selector('[class*="author"], [class*="nickname"]')
                    if author_el:
                        note_data["author"] = await author_el.inner_text()
                    
                    if note_data["title"]:
                        result["notes"].append(note_data)
                        analyzed += 1
                        print(f"   [{analyzed}/{count}] {note_data['title'][:30]}... | ❤️ {note_data['likes']}")
                    
                except Exception:
                    pass
            
            # 滚动加载更多
            await page.evaluate("window.scrollBy(0, 800)")
            random_delay(DELAY_MEDIUM)
            
        except Exception as e:
            print(f"采集出错: {e}")
            break
    
    print(f"\n📊 共采集 {len(result['notes'])} 篇竞品笔记")
    return result


# ============================================================
# 笔记发布
# ============================================================

async def publish_note(page, title, content, image_paths, tags=None):
    """
    发布一篇笔记
    
    参数：
        page: Playwright page
        title: 笔记标题
        content: 笔记正文
        image_paths: 图片文件路径列表
        tags: 标签列表
    
    返回：是否发布成功
    """
    print(f"📝 准备发布笔记: {title[:30]}...")
    
    try:
        # 1. 导航到发布页面
        # 通常需要点击底部的 "+" 按钮
        publish_btn = await page.query_selector('[class*="publish"], [class*="create"], [class*="post-btn"]')
        if publish_btn:
            await publish_btn.click()
            random_delay(DELAY_MEDIUM)
        
        # 2. 上传图片
        if image_paths:
            print(f"   📷 上传 {len(image_paths)} 张图片...")
            file_input = await page.query_selector('input[type="file"]')
            if file_input:
                await file_input.set_input_files(image_paths)
                random_delay(DELAY_LONG)
                print("   ✅ 图片上传完成")
        
        # 3. 填写标题
        print(f"   ✏️ 填写标题...")
        title_input = await page.query_selector('[class*="title"] input, [placeholder*="标题"]')
        if title_input:
            await title_input.click()
            random_delay(DELAY_SHORT)
            for char in title:
                await page.keyboard.type(char, delay=human_type_delay() * 1000)
            random_delay(DELAY_SHORT)
        
        # 4. 填写正文
        print(f"   ✏️ 填写正文 ({len(content)} 字)...")
        content_input = await page.query_selector('[class*="content"] textarea, [class*="editor"], [placeholder*="正文"]')
        if content_input:
            await content_input.click()
            random_delay(DELAY_SHORT)
            # 正文较长，可以直接粘贴
            await content_input.fill(content)
            random_delay(DELAY_MEDIUM)
        
        # 5. 添加标签
        if tags:
            print(f"   🏷️ 添加标签: {', '.join(tags)}")
            tag_content = " ".join([f"#{tag}" for tag in tags])
            # 在正文末尾追加标签
            await page.keyboard.type(f"\n\n{tag_content}")
            random_delay(DELAY_SHORT)
        
        # 6. 点击发布
        submit_btn = await page.query_selector('[class*="submit"], [class*="publish-btn"], button:has-text("发布")')
        if submit_btn:
            await submit_btn.click()
            random_delay(DELAY_LONG)
            print("   ✅ 笔记已发布！")
            return True
        else:
            print("   ⚠️ 未找到发布按钮")
            return False
        
    except Exception as e:
        print(f"   ❌ 发布出错: {e}")
        return False


# ============================================================
# 互动维护
# ============================================================

async def daily_interact(page, duration_minutes=30):
    """
    日常互动操作（刷内容 + 回复评论）
    """
    print(f"🤝 开始日常互动 ({duration_minutes} 分钟)")
    
    stats = {
        "notes_viewed": 0,
        "likes": 0,
        "comments_replied": 0,
        "duration": duration_minutes,
    }
    
    start_time = time.time()
    
    # 1. 刷发现页
    await navigate_to_xhs(page)
    half_time = duration_minutes * 30  # 一半时间刷内容
    
    while (time.time() - start_time) < half_time:
        await simulate_scroll(page, 10)
        
        # 随机点赞
        if random.random() < 0.1:
            try:
                like_btns = await page.query_selector_all('[class*="like"]:not([class*="liked"])')
                if like_btns:
                    btn = random.choice(like_btns[:5])
                    await btn.click()
                    stats["likes"] += 1
                    random_delay(DELAY_SHORT)
            except Exception:
                pass
        
        stats["notes_viewed"] += 1
    
    # 2. 回复自己笔记的评论
    print("   📬 检查并回复评论...")
    try:
        # 导航到个人主页的消息/评论区
        # 具体选择器需要根据实际页面调整
        me_btn = await page.query_selector('[class*="me"], [class*="profile"]')
        if me_btn:
            await me_btn.click()
            random_delay(DELAY_MEDIUM)
        
        # 查看消息/评论
        msg_btn = await page.query_selector('[class*="message"], [class*="notification"]')
        if msg_btn:
            await msg_btn.click()
            random_delay(DELAY_MEDIUM)
        
        print(f"   回复了 {stats['comments_replied']} 条评论")
    except Exception as e:
        print(f"   回复评论出错: {e}")
    
    print(f"\n📊 互动统计:")
    print(f"   浏览: {stats['notes_viewed']} 篇")
    print(f"   点赞: {stats['likes']} 次")
    print(f"   回复评论: {stats['comments_replied']} 条")
    
    return stats


# ============================================================
# 账号状态检查
# ============================================================

async def check_account_status(page):
    """
    检查账号状态
    - 是否有恭喜提示
    - 是否能投薯条推广
    - 是否有违规通知
    """
    status = {
        "timestamp": datetime.now().isoformat(),
        "logged_in": False,
        "congratulation": None,
        "can_promote": None,
        "violations": [],
        "notes_count": 0,
        "followers": 0,
    }
    
    print("🔍 检查账号状态...")
    
    # 检查登录
    status["logged_in"] = await check_login_status(page)
    if not status["logged_in"]:
        print("   ❌ 未登录")
        return status
    
    print("   ✅ 已登录")
    
    # 导航到个人主页
    try:
        me_btn = await page.query_selector('[class*="me"], [class*="profile"], [class*="sidebar-user"]')
        if me_btn:
            await me_btn.click()
            random_delay(DELAY_MEDIUM)
        
        # 获取粉丝数和笔记数
        # 具体选择器需要根据实际页面调整
        followers_el = await page.query_selector('[class*="fans"] [class*="count"]')
        if followers_el:
            status["followers"] = await followers_el.inner_text()
        
        notes_el = await page.query_selector('[class*="notes"] [class*="count"]')
        if notes_el:
            status["notes_count"] = await notes_el.inner_text()
        
    except Exception as e:
        print(f"   获取个人信息出错: {e}")
    
    # 检查消息/通知中的违规或恭喜
    try:
        notification_btn = await page.query_selector('[class*="notification"], [class*="message"]')
        if notification_btn:
            await notification_btn.click()
            random_delay(DELAY_MEDIUM)
            
            notifications = await page.query_selector_all('[class*="notification-item"], [class*="msg-item"]')
            for notif in notifications[:10]:
                text = await notif.inner_text()
                if "恭喜" in text:
                    status["congratulation"] = text
                    print(f"   🎉 发现恭喜提示: {text[:50]}")
                if "违规" in text or "违反" in text:
                    status["violations"].append(text)
                    print(f"   ⚠️ 发现违规通知: {text[:50]}")
    except Exception as e:
        print(f"   检查通知出错: {e}")
    
    print(f"\n📊 账号状态:")
    print(f"   笔记数: {status['notes_count']}")
    print(f"   粉丝数: {status['followers']}")
    print(f"   恭喜提示: {'有' if status['congratulation'] else '无'}")
    print(f"   违规通知: {len(status['violations'])} 条")
    
    return status


# ============================================================
# 主程序
# ============================================================

async def main():
    parser = argparse.ArgumentParser(description="小红书浏览器自动化工具")
    parser.add_argument("--action", required=True, 
                       choices=["nurture", "publish", "interact", "keywords", 
                               "analyze", "check-status", "check-relevance"],
                       help="执行的操作类型")
    parser.add_argument("--account", default="default", help="账号标识")
    parser.add_argument("--day", type=int, help="养号第几天")
    parser.add_argument("--keywords", help="关键词（逗号分隔）")
    parser.add_argument("--query", help="搜索查询词")
    parser.add_argument("--title", help="笔记标题")
    parser.add_argument("--content", help="笔记正文")
    parser.add_argument("--images", help="图片路径（逗号分隔）")
    parser.add_argument("--tags", help="标签（逗号分隔）")
    parser.add_argument("--duration", type=int, default=30, help="操作时长（分钟）")
    parser.add_argument("--count", type=int, default=20, help="采集数量")
    parser.add_argument("--output", default="./xhs-output", help="输出目录")
    parser.add_argument("--headless", action="store_true", help="无头模式（不建议）")
    
    args = parser.parse_args()
    
    # 确保输出目录存在
    os.makedirs(args.output, exist_ok=True)
    
    # 启动浏览器
    print(f"🚀 启动隔离浏览器 (账号: {args.account})")
    pw, context, page = await launch_browser(args.account, args.headless)
    
    try:
        # 导航到小红书
        await navigate_to_xhs(page)
        
        # 检查登录状态
        if not await check_login_status(page):
            await wait_for_manual_login(page)
        
        # 执行对应操作
        if args.action == "nurture":
            keywords = args.keywords.split(",") if args.keywords else ["默认关键词"]
            stats = await nurture_session(page, keywords, args.duration)
            
            # 保存统计数据
            output_file = os.path.join(args.output, f"nurture-day{args.day or 0}-{datetime.now().strftime('%H%M')}.json")
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
            print(f"\n💾 统计数据已保存到: {output_file}")
        
        elif args.action == "publish":
            image_paths = args.images.split(",") if args.images else []
            tags = args.tags.split(",") if args.tags else []
            success = await publish_note(page, args.title or "", args.content or "", image_paths, tags)
            print(f"发布结果: {'成功' if success else '失败'}")
        
        elif args.action == "interact":
            stats = await daily_interact(page, args.duration)
            output_file = os.path.join(args.output, f"interact-{datetime.now().strftime('%Y%m%d-%H%M')}.json")
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
        
        elif args.action == "keywords":
            data = await collect_keywords(page, args.query or "默认")
            output_file = os.path.join(args.output, f"keywords-{datetime.now().strftime('%Y%m%d')}.json")
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 关键词数据已保存到: {output_file}")
        
        elif args.action == "analyze":
            data = await analyze_competitors(page, args.query or "默认", args.count)
            output_file = os.path.join(args.output, f"competitors-{datetime.now().strftime('%Y%m%d')}.json")
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 竞品数据已保存到: {output_file}")
        
        elif args.action == "check-status":
            status = await check_account_status(page)
            output_file = os.path.join(args.output, f"status-{datetime.now().strftime('%Y%m%d-%H%M')}.json")
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(status, f, ensure_ascii=False, indent=2)
        
        elif args.action == "check-relevance":
            keywords = args.keywords.split(",") if args.keywords else []
            relevant, total = await check_discovery_relevance(page, keywords)
            print(f"相关度: {relevant}/{total}")
    
    finally:
        print("\n🔒 关闭浏览器...")
        await close_browser(pw, context)


if __name__ == "__main__":
    asyncio.run(main())
