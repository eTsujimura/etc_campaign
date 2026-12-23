import streamlit as st
from supabase import create_client
from datetime import datetime
import pandas as pd

# =====================
# 設定
# =====================
MAX_LIMIT = int(st.secrets["LIMIT_CNT"])  # 上限数

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_ANON_KEY"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# =====================
# Get current count
# =====================
count_response = supabase.table("entries").select("id", count="exact").execute()
current_count = count_response.count or 0


# =====================
# Display
# =====================
st.title("中型シリーズお乗り換えキャンペーン")
st.warning("対象モデル : T40除く")


cnt = f"**{current_count} / {MAX_LIMIT}**"
st.metric(label="現在の受付数", value=cnt,)


# =====================
# 受付可能判定
# =====================
accepting = current_count < MAX_LIMIT
if not accepting:
    st.error("受付は終了しました。")

# =====================
# Input
# =====================
if accepting:
    name = st.text_input("ディーラー名(登録済一覧には表示されません)")
    vin = st.text_input("VIN(下6桁)")
    # st.warning("VIN以外も入力可能ですが、公開URLですのでお客様の名前などは入力しないでください")



# =====================
# 申込ボタン
# =====================
    if st.button("申し込む"):
        name = name.strip()
        vin = vin.strip().upper()
        
        if not name or not vin:
            st.warning("ディーラー名とVINを入力してください")
            st.stop()

        import re

        if not re.match(r"^[A-Za-z0-9]{6}$", vin):
            st.error("VINは英数字6桁で入力してください")
            st.stop()

        # --- Double check before execution ---
        latest = supabase.table("entries").select("id", count="exact").execute()
        latest_count = latest.count or 0

        if latest_count >= MAX_LIMIT:
            st.error("申し訳ありません。直前で受付上限に達しました。")
            st.stop()

        # --- INSERT ---

        try:
            # --- INSERT ---
            insert = supabase.table("entries").insert({
                "dlr_name": name,
                "vin": vin,
                "created_at": datetime.utcnow().isoformat()
            }).execute()

            if insert.data:
                receipt_id = insert.data[0]["id"]
                st.success("受付が完了しました")
                st.write(f"✅ 受付番号：**{receipt_id}**")
                st.write(f"VIN：{vin}")
                st.write(f"受付日時：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                st.write("クレジットノート発行依頼書に受付番号を記載して、必要書類と一緒に申請してください。")
                st.write("登録の確認はこのページの下記「登録内容一覧」をご確認ください。")
                st.write("尚、受付番号に関わらず、車両登録完了後にクレジットノート発行依頼書にて申請があった時点でキャンペーン適用と致します。")
                st.write("ご不明な点等ございましたら、TMJまでご連絡ください。")

                if st.button("OK(リロード)"):
                    st.rerun()

            else:
                st.error("受付処理に失敗しました")

        except Exception as e:
            st.error(f"エラー: {e}")


# =====================
# 一覧表示
# =====================
st.subheader("登録済み一覧")


list_data = supabase.table("entries").select("id, vin").order("id").execute()

if list_data.data:
    df = pd.DataFrame(list_data.data)
    df = df.rename(columns={
        "id": "受付番号",
        "vin": "VIN"
    })

    st.dataframe(df, height=300, use_container_width=True)
else:
    st.write("まだ登録がありません")





