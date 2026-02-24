import streamlit as st
import random
import json
from gtts import gTTS
from io import BytesIO

# --- 1. 資料庫連線與偵錯邏輯 ---
def load_data():
    try:
        with open('vocab.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("❌ 找不到 `vocab.json` 檔案！請確認它跟 `vn_app.py` 放在同一個資料夾。")
        return []
    except json.JSONDecodeError as e:
        st.error(f"❌ 你的 `vocab.json` 格式有錯 (可能是漏了逗號或括號)。\n系統偵測錯誤在：{e}")
        return []

# --- 2. 語音生成引擎 ---
def play_audio(text):
    try:
        tts = gTTS(text=text, lang='vi', slow=False)
        fp = BytesIO()
        tts.write_to_fp(fp)
        return fp
    except:
        return None

# --- 3. App 主介面 ---
def main():
    st.set_page_config(page_title="南越語實戰 App", layout="wide")
    st.title("🇻🇳 南越語 (Giọng Sài Gòn) 學習系統")
    
    all_data = load_data()
    
    if all_data:
        st.success(f"✅ 成功連線！目前資料庫共有 **{len(all_data)}** 個單字。")
    else:
        st.warning("請先修正資料庫問題，才能開始學習喔！")
        return

    # 抓取所有分類
    categories = sorted(list(set([d.get('category', '未分類') for d in all_data])))

    tab1, tab2 = st.tabs(["📚 核心單字庫", "🎯 隨堂聽力測驗"])

    # --- Tab 1: 單字庫 ---
    with tab1:
        st.subheader("瀏覽與發音練習")
        filter_cat = st.selectbox("📂 選擇分類", ["全部"] + categories)
        
        display_data = all_data if filter_cat == "全部" else [d for d in all_data if d.get('category') == filter_cat]
        
        for i, item in enumerate(display_data):
            with st.expander(f"{item.get('word', '')} ({item.get('cn_word', '')})"):
                st.write(f"**【例句】** {item.get('example', '')}")
                st.write(f"**【翻譯】** {item.get('cn_example', '')}")
                st.caption(f"💡 筆記：{item.get('note', '')}")
                
                col1, col2 = st.columns(2)
                if col1.button(f"🔊 聽單字", key=f"w_{i}"):
                    st.audio(play_audio(item.get('word', '')))
                if col2.button(f"🔊 聽例句", key=f"e_{i}"):
                    st.audio(play_audio(item.get('example', '')))

    # --- Tab 2: 測驗模式 (支援範圍選擇與完整語音) ---
    with tab2:
        st.subheader("聽力與翻譯挑戰")
        
        # 1. 測驗範圍選擇器
        st.write("請設定您的測驗範圍：")
        selected_cats = st.multiselect("🎯 選擇想測驗的分類 (可多選，全不選則代表測試「全部單字」)：", categories, default=[])
        
        # 根據選擇過濾出專屬題庫
        quiz_data = [d for d in all_data if d.get('category') in selected_cats] if selected_cats else all_data
        
        # 防呆機制：題庫必須至少有 4 個字才能出題 (因為要有 4 個選項)
        if len(quiz_data) < 4:
            st.warning("⚠️ 目前勾選的分類單字數量不足，請多選幾個分類，題庫至少需要 4 個單字喔！")
            return

        # 2. 抽題邏輯
        def generate_new_quiz():
            new_q = random.choice(quiz_data)
            opts = [new_q.get('word', '')]
            while len(opts) < 4:
                fake_ans = random.choice(quiz_data).get('word', '')
                if fake_ans not in opts:
                    opts.append(fake_ans)
            random.shuffle(opts)
            st.session_state.quiz = new_q
            st.session_state.quiz_options = opts

        # 如果保險箱沒題目，或是目前的題目「不屬於」你剛剛換的新範圍，就立刻重新抽題
        if 'quiz' not in st.session_state or st.session_state.quiz not in quiz_data:
            generate_new_quiz()
            
        if st.button("🔄 隨機抽一題"):
            generate_new_quiz()
            
        q = st.session_state.quiz
        opts = st.session_state.quiz_options
        
        # 3. 顯示題目與選項
        st.info(f"請問中文「 **{q.get('cn_word', '')}** 」的南越語怎麼說？")
        ans = st.radio("請選擇正確答案：", opts)
        
        # 4. 對答與語音播放區塊
        if st.button("確認答案"):
            if ans == q.get('word', ''):
                st.success("🎉 答對了！非常厲害！")
                
                # 顯示完整的學習資訊
                st.markdown("---")
                st.write(f"**【例句】** {q.get('example', '')}")
                st.write(f"**【翻譯】** {q.get('cn_example', '')}")
                st.caption(f"💡 筆記：{q.get('note', '')}")
                
                # 獨立的語音播放器
                c1, c2 = st.columns(2)
                with c1:
                    st.write("🎧 單字發音：")
                    st.audio(play_audio(q.get('word', '')))
                with c2:
                    st.write("🎧 例句發音：")
                    st.audio(play_audio(q.get('example', '')))
            else:
                st.error("❌ 答錯了，再思考一下！")

if __name__ == "__main__":
    main()