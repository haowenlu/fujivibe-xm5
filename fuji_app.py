import numpy as np
import streamlit as st
from PIL import Image, ImageEnhance

# 1. 页面基本配置
st.set_page_config(
    page_title="FujiVibe AI - X-M5 极致视觉版", page_icon="📷", layout="wide"
)

# 2. 注入富士极简白高端美学 CSS 样式（解决看不清的问题，增加精致感）
st.markdown(
    """
    <style>
    /* 全局背景色调为曜石黑 */
    .stApp {
        background-color: #111111;
        color: #FFFFFF;
    }

    /* 自定义精致的高反差卡片样式：纯白底色，深灰文字 */
    .fuji-card {
        background-color: #FFFFFF;
        padding: 22px;
        border-radius: 12px;
        border-left: 5px solid #FF5000; /* 富士橙 */
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
    }

    .param-label {
        font-size: 13px;
        color: #666666;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 6px;
        letter-spacing: 0.5px;
    }

    .param-value {
        font-size: 19px;
        color: #111111;
        font-weight: 700;
    }

    /* 隐藏 Streamlit 原生自带的某些暗色组件边框 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        color: #111111 !important;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03) !important;
        border: 1px solid #EAEAEA !important;
        border-left: 4px solid #FF5000 !important;
        border-radius: 10px !important;
        padding: 15px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# 3. 数字化胶片模拟预览引擎（核心算法：模拟富士真实发色倾向）
def simulate_fuji_film(img, env):
    # 转为 RGB 确保通道不出错
    preview_img = img.convert("RGB")

    if env == "强光高反差":  # Classic Chrome 风格：低饱和、高对比
        preview_img = ImageEnhance.Contrast(preview_img).enhance(1.3)
        preview_img = ImageEnhance.Color(preview_img).enhance(0.7)
    elif env == "暗光夜景":  # Reala Ace 风格：色彩通透、色彩微调
        preview_img = ImageEnhance.Contrast(preview_img).enhance(1.1)
        preview_img = ImageEnhance.Color(preview_img).enhance(1.2)
    elif env == "温暖黄昏/室内温光":  # Nostalgic Neg 风格：温暖琥珀色、低对比
        preview_img = ImageEnhance.Contrast(preview_img).enhance(0.9)
        # 矩阵色彩微调，增加红色和黄色通道（暖调）
        r, g, b = preview_img.split()
        r = r.point(lambda i: min(255, int(i * 1.1)))
        b = b.point(lambda i: int(i * 0.9))
        preview_img = Image.merge("RGB", (r, g, b))
    elif env == "阴天/冷调忧郁":  # Classic Neg 风格：高反差、青色阴影
        preview_img = ImageEnhance.Contrast(preview_img).enhance(1.3)
        r, g, b = preview_img.split()
        g = g.point(lambda i: min(255, int(i * 1.05)))  # 偏青绿
        b = b.point(lambda i: min(255, int(i * 1.08)))
        preview_img = Image.merge("RGB", (r, g, b))
    else:  # 标准日间 - Astia 柔和日常
        preview_img = ImageEnhance.Color(preview_img).enhance(1.1)

    return preview_img


# 4. App 顶部视觉设计
st.title("📷 FUJIVIBE AI // X-M5")
st.caption("✨ 富士口袋机智能化光线适配方案 | 顶奢高反差 UI 版")
st.divider()

# 创建全局左右大版面布局
left_col, right_col = st.columns([1.1, 1], gap="large")

with left_col:
    st.subheader("🖼️ 影像实时暗房 (Darkroom)")
    uploaded_file = st.file_uploader(
        "选择或拖拽环境图像（JPG/PNG）", type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:
        # 读取原始图片
        orig_image = Image.open(uploaded_file)

        # ---- 智能环境分析核心算法 ----
        # 缩小图片以加快计算
        img_resized = orig_image.resize((100, 100)).convert("RGB")
        img_array = np.array(img_resized)
        # 计算感知亮度 (人眼算法)
        avg_r = np.mean(img_array[:, :, 0])
        avg_g = np.mean(img_array[:, :, 1])
        avg_b = np.mean(img_array[:, :, 2])
        avg_brightness = 0.299 * avg_r + 0.587 * avg_g + 0.114 * avg_b

        # 精准判定
        if avg_brightness > 160:
            env_tag = "强光高反差"
        elif avg_brightness < 75:
            env_tag = "暗光夜景"
        elif avg_r > avg_b * 1.2:
            env_tag = "温暖黄昏/室内温光"
        elif avg_b > avg_r * 1.15:
            env_tag = "阴天/冷调忧郁"
        else:
            env_tag = "标准日间"

        # 生成调整后的胶片模拟图像
        fuji_preview = simulate_fuji_film(orig_image, env_tag)

        # 完美呈现：Before & After 左右分栏对比
        preview_col1, preview_col2 = st.columns(2)
        with preview_col1:
            st.image(orig_image, caption="原始现场照 (Before)", use_container_width=True)
        with preview_col2:
            st.image(
                fuji_preview,
                caption=f"X-M5 预期机内成片效果 (After - {env_tag}优化)",
                use_container_width=True,
            )

with right_col:
    st.subheader("⚙️ 针对 X-M5 优化之配方参数")

    if uploaded_file is None:
        st.info("👋 欢迎！请在左侧上传一张环境照片，App 将立刻为您推演参数。")
    else:
        # 数据匹配
        if env_tag == "强光高反差":
            rec_name = "经典铬黄复古 (Classic Chrome)"
            p_sim, p_wb, p_dr, p_tones, p_color, p_grain, p_chrome, p_sharp = (
                "CLASSIC CHROME (CC)",
                "晴天 / R:+2 B:-4",
                "DR400",
                "高光:-1.0 / 阴影:+1.5",
                "+1",
                "弱 / 小",
                "强 / 蓝色强",
                "锐度:+1 / NR:-2",
            )
        elif env_tag == "暗光夜景":
            rec_name = "都市冷调电影 (Reala Ace)"
            p_sim, p_wb, p_dr, p_tones, p_color, p_grain, p_chrome, p_sharp = (
                "REALA ACE (转盘原生)",
                "自动(白点优先) / R:-1 B:+3",
                "DR100",
                "高光:0 / 阴影:-1.0",
                "+2",
                "关闭",
                "强",
                "锐度:0 / NR:-1",
            )
        elif env_tag == "温暖黄昏/室内温光":
            rec_name = "温暖复古物语 (Nostalgic Neg)"
            p_sim, p_wb, p_dr, p_tones, p_color, p_grain, p_chrome, p_sharp = (
                "NOSTALGIC Neg. (NN)",
                "自动 / R:+4 B:-5",
                "DR200",
                "高光:-1.5 / 0.5",
                "-1",
                "强 / 大",
                "弱",
                "锐度:-1 / NR:-4",
            )
        elif env_tag == "阴天/冷调忧郁":
            rec_name = "经典负片低落感 (Classic Neg)"
            p_sim, p_wb, p_dr, p_tones, p_color, p_grain, p_chrome, p_sharp = (
                "CLASSIC Neg. (NC)",
                "阴天 / R:+1 B:-2",
                "DR400",
                "高光:+1.0 / 阴影:+2.0",
                "-2",
                "强 / 小",
                "关闭",
                "锐度:0 / NR:-2",
            )
        else:
            rec_name = "柔和日常元气 (Astia)"
            p_sim, p_wb, p_dr, p_tones, p_color, p_grain, p_chrome, p_sharp = (
                "ASTIA / SOFT",
                "自动 / R:0 B:0",
                "DR100",
                "高光:0 / 阴影:0",
                "+1",
                "关闭",
                "弱",
                "锐度:0 / NR:-2",
            )

        # 核心看板渲染
        st.markdown(
            f"""
            <div style="background-color: #FFFFFF; color: #111111; padding: 15px 20px; border-radius: 10px; border-bottom: 3px solid #FF5000; margin-bottom: 25px;">
                <span style="font-size: 12px; color: #FF5000; font-weight: bold; letter-spacing: 1px;">ENVIRONMENT // {env_tag}</span>
                <h3 style="color: #111111 !important; margin: 5px 0 0 0; font-size: 22px;">推荐基准：{rec_name}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 采用纯粹的 HTML 明亮卡片进行精致排版（彻底解决对比度低、看不清的问题）
        params = [
            ("胶片模拟转盘位置 (Film Simulation)", p_sim),
            ("白平衡偏移 (WB Shift)", p_wb),
            ("动态范围 (Dynamic Range)", p_dr),
            ("高光 / 阴影色调 (Tones)", p_tones),
            ("色彩设置 (Color)", p_color),
            ("颗粒效果 (Grain Effect)", p_grain),
            ("色彩增强 (Color Chrome)", p_chrome),
            ("锐度与降噪 (Sharp / NR)", p_sharp),
        ]

        # 每行排列两张精美卡片
        for i in range(0, len(params), 2):
            p_col1, p_col2 = st.columns(2)
            with p_col1:
                st.markdown(
                    f"""<div class="fuji-card"><div class="param-label">{params[i][0]}</div><div class="param-value">{params[i][1]}</div></div>""",
                    unsafe_allow_html=True,
                )
            with p_col2:
                if i + 1 < len(params):
                    st.markdown(
                        f"""<div class="fuji-card"><div class="param-label">{params[i + 1][0]}</div><div class="param-value">{params[i + 1][1]}</div></div>""",
                        unsafe_allow_html=True,
                    )