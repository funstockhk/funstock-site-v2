"""Buyer-facing expansions. Does not add cases, certificates, MOQ, lead times, or results."""


def _nav(ui, cases_label):
    for item in ui["nav"]:
        if item["id"] == "cases":
            item["label"] = cases_label
    ui["crumb"]["cases"] = cases_label


def apply(locale, ui, pages):
    if locale == "zh-Hant":
        _hant(ui, pages)
    elif locale == "zh-Hans":
        _hans(ui, pages)
    else:
        _en(ui, pages)


def _hant(ui, pages):
    _nav(ui, "合作方式")
    ui["submit_note"] = "送出前可先看私隱說明。我們以書面回覆確認範圍，不在此頁承諾規格、認證、起訂量或交期。"
    pages["thanks"]["preview_text"] = "欄位檢查已通過。若需要書面回覆，請同時寫信到 Funstockhk@gmail.com。收集了哪些欄位，見私隱說明。"
    pages["thanks"]["default_text"] = "如果你剛剛沒有完成表單，代表這次沒有留下詢價。需要聯絡請寫信到 Funstockhk@gmail.com。"
    home = pages["home"]
    home["you_label"] = "你提供"
    home["us_label"] = "我們做"
    home["audiences_title"] = "適合哪些情況"
    home["audiences"] = [
        {"title": "海外買家找供應", "text": "要找消費電子、五金或配件，並希望尋源、驗貨和出口放在同一張桌子上。"},
        {"title": "品牌或工廠要開店", "text": "產品已有，想討論 Amazon、Shopee、TikTok 或品牌站，先把範圍說清楚。"},
        {"title": "需要方案討論", "text": "FPC、結構或功能還未定，想先做技術討論，再決定是否打樣。"},
        {"title": "已有供應，要核對", "text": "供應商已找到，需要有人協助看樣、驗貨或安排出口單證。"},
    ]
    home["window_title"] = "為什麼放在香港"
    home["window"] = [
        "香港是物流和金融往來的窗口。詢價、樣品和單證可以在這裡用中文或英文對齊，再連到產地和目的地市場。",
        "這只說明協調位置，不代表年限、客戶數量或回覆時長。那些數字不在本站列出。",
    ]
    home["trade_steps"] = [
        {"title": "尋源與打樣", "text": "先對上市場和貨，再看樣品與初步報價。", "you": "目標市場、品類、數量區間。", "us": "按條件找源頭並整理樣品意見。"},
        {"title": "排產與驗貨", "text": "訂單確認後才排產，並做中期與尾期驗貨。", "you": "確認後的規格與訂單。", "us": "跟進排產，並在約定節點驗貨。"},
        {"title": "報關與物流", "text": "準備出口單證，安排海運或空運。", "you": "收貨資料與貿易條款。", "us": "整理單證並對接承運。"},
        {"title": "交付", "text": "交到海外倉，或直接交給採購方。", "you": "倉儲或收貨安排。", "us": "跟到交付節點並書面確認。"},
    ]
    home["dtc_steps"] = [
        {"title": "開店與備案", "text": "協助 Amazon、Shopee 或 Shopify 的註冊與品牌備案。", "you": "主體資料與目標站點。", "us": "按平台要求整理開店材料。"},
        {"title": "選品與頁面", "text": "確定主推款，做詳情頁與關鍵詞。", "you": "產品資料與賣點。", "us": "整理頁面與關鍵詞建議。"},
        {"title": "廣告與內容", "text": "站內廣告，加上短視頻或達人內容。若方案不含這部分，就不會做。", "you": "預算與可公開的素材。", "us": "只做書面範圍裡列明的投放或內容。"},
        {"title": "復盤", "text": "按月看數據，再調整選品與投放。", "you": "後台權限與上月數據。", "us": "書面復盤，不把數字寫成銷售承諾。"},
    ]
    home["faq_title"] = "常見問題"
    home["faqs"] = [
        {"q": "起訂量和交期為什麼不寫在網上？", "a": "每張單的規格不同。未列出的規格、認證、起訂量與交期，以書面詢價確認。"},
        {"q": "代運營是否保證銷量？", "a": "不保證銷量、GMV 或排名。書面範圍只寫要做的工作。"},
        {"q": "店鋪歸誰？", "a": "店鋪主體歸客戶。我們按約定範圍操作，不把店鋪寫成自己的資產。"},
        {"q": "已有店鋪可以接手嗎？", "a": "可以討論。請說明平台、站點和目前卡在哪一步。"},
        {"q": "FPC 是自有產線嗎？", "a": "本站把 FPC 寫成貿易與技術討論，不公布工廠能力數字，也不聲稱自有產線。"},
        {"q": "詢價最少要附什麼？", "a": "公司、品類、目標市場和數量區間。圖檔、認證要求和是否上架可以後補。"},
    ]
    home["detail_label"] = "詳細流程：你提供／我們做"
    home["checklist_title"] = "詢價時建議附上"
    home["checklist"] = [
        "品類：消費電子、五金門鎖、FPC，或電商代運營。",
        "目標市場，以及貨或店要去哪個平台。",
        "數量區間；不確定就選「尚未確定」。",
        "已知的認證或測試要求；沒有就留空。",
        "圖檔、規格或賣點。沒有檔案也可以先用文字描述。",
    ]
    about = pages["about"]
    about["paragraphs"] = [
        "趣倉有限公司（FUNSTOCK LIMITED）在香港做跨境貿易協調和技術服務。辦公室在屯門工業中心。",
        "合作從詢價開始：先確認需求，再書面報價，然後才執行和交付。未寫進報價的項目，不當作已經包含。",
        "服務對象包括找供應的海外買家、要開店的品牌或工廠，以及需要 FPC 或五金方案討論的團隊。",
    ]
    about["lines_title"] = "四條業務線"
    about["lines"] = [
        {"title": "技術咨詢與開發", "text": "消費電子、智能硬件和 FPC 的方案討論與定制開發。"},
        {"title": "進出口貿易", "text": "尋源、驗貨、單證和國際運輸的協調。"},
        {"title": "跨境電商代運營", "text": "Amazon、Shopee、TikTok 與品牌站的開店、頁面和約定範圍內的營銷。"},
        {"title": "營銷策劃", "text": "圍繞已確認的產品，討論內容、廣告和頁面，不另報銷售結果。"},
    ]
    about["collab_title"] = "合作怎麼走"
    about["collab"] = [
        {"title": "詢價", "text": "留下公司、品類、市場和數量區間。"},
        {"title": "確認需求", "text": "缺的規格、認證或檔案會在回覆裡列出來。"},
        {"title": "報價", "text": "範圍、價格和未包含項目以書面為準。"},
        {"title": "執行", "text": "只做報價裡寫明的尋源、開發、驗貨或運營工作。"},
        {"title": "交付", "text": "貨交到約定地點，或把店鋪工作交到約定節點。"},
    ]
    about["values_title"] = "誠信 · 專業 · 共贏"
    about["values"] = [
        {"title": "誠信", "text": "網上沒寫的數字就不寫。規格和價格以書面確認。"},
        {"title": "專業", "text": "貿易單證、驗貨節點和店鋪工作按約定範圍做。"},
        {"title": "共贏", "text": "範圍說清楚再開始，避免把未包含的工作當成承諾。"},
    ]
    _product_hant(pages)
    _ecom_hant(pages)
    pages["cases"].update({
        "title": "合作方式｜趣倉有限公司",
        "description": "趣倉的合作方式分為貿易訂單、定制開發和店鋪代運營。真實客戶案例會在素材確認後再刊登，本頁沒有客戶名稱或成效數字。",
        "kicker": "How we work",
        "h1": "合作方式",
        "lede": "這裡說明常見的項目類型，不是客戶案例。真實案例會在素材確認後再刊登。",
        "types": [
            {"title": "貿易訂單", "text": "尋源、打樣、驗貨、出口單證和交付。規格與價格在報價裡寫明。"},
            {"title": "定制開發", "text": "消費電子、五金或 FPC 的方案討論。先確認要改的結構或功能，再決定打樣。"},
            {"title": "店鋪代運營", "text": "按套餐或書面範圍做開店、頁面和約定內的廣告或內容。不保證銷量。"},
        ],
        "note": "客戶名稱、項目結果和銷售數字都不在本頁。素材確認後才會另開案例。",
        "cta": "按這種方式開始詢價",
    })
    pages["contact"]["prep_title"] = "詢價時建議附上"
    pages["contact"]["prep"] = [
        {"title": "消費電子", "items": ["品類或用途", "目標市場", "數量區間", "已知認證要求", "是否要改結構或上架"]},
        {"title": "五金門鎖", "items": ["應用場景", "圖紙或圖號", "材質與表面要求", "測試要求", "數量區間"]},
        {"title": "FPC", "items": ["單面、雙面或多層", "Gerber 或疊構（如有）", "用途與彎折", "是否配整機", "數量與階段"]},
        {"title": "電商代運營", "items": ["平台與站點", "新店或已有店", "想討論的套餐", "現有素材", "不包含廣告時請註明"]},
    ]
    pages["contact"]["after_title"] = "提交之後"
    pages["contact"]["after"] = [
        {"title": "收到詢價", "text": "我們查看表單裡的品類、市場和數量。"},
        {"title": "澄清缺口", "text": "缺的規格、檔案或認證要求會在回覆裡問。"},
        {"title": "書面回覆", "text": "報價或方案以書面為準。本頁不寫回覆時限。"},
    ]


def _product_hant(pages):
    pages["electronics"]["paragraphs"] = [
        "如果你要買穿戴、配件或音頻產品，可以把用途、市場和數量區間寫在同一封詢價裡。",
        "結構、功能或包裝若要改，先說要改哪一點。是否打樣，等書面確認後再定。",
    ]
    pages["electronics"]["highlights_title"] = "可以分開討論的子類"
    pages["electronics"]["highlights"] = [
        {"title": "智能穿戴", "text": "手環、耳機等隨身設備。可討論結構、功能和包裝，不在此列型號。"},
        {"title": "數碼配件", "text": "充電、連接和手機周邊。接口和包裝要求請寫進詢價。"},
        {"title": "音頻", "text": "耳機與音頻成品。外觀和包裝可以一併說明。"},
        {"title": "上架", "text": "若同時要開店，請註明平台。代運營是否包含廣告，看書面範圍。"},
    ]
    pages["electronics"]["flow_title"] = "貿易採購路徑"
    pages["electronics"]["flow_kicker"] = "需求 → 尋源打樣 → 確認訂單 → 驗貨 → 單證運輸 → 交付"
    pages["electronics"]["flow_kind"] = "trade"
    pages["electronics"]["flow"] = [
        {"title": "需求", "text": "先寫品類、目標市場和數量區間。認證要求知道就附上，不知道留空。"},
        {"title": "尋源／打樣", "text": "按這個需求找源頭。要改結構或包裝時，先看樣品再談訂單。"},
        {"title": "確認訂單", "text": "規格和價格以書面訂單為準，網上文字不是報價。"},
        {"title": "驗貨", "text": "中期與尾期驗貨只在約定的節點做。"},
        {"title": "單證與運輸", "text": "出口單證、海運或空運寫進報價，不另編交期。"},
        {"title": "交付", "text": "交到約定倉庫或收貨人。"},
    ]
    pages["electronics"]["checklist_title"] = "消費電子詢價清單"
    pages["electronics"]["checklist"] = ["品類或用途", "目標市場", "數量區間", "認證或測試要求（沒有就留空）", "是否定制", "是否要上架，以及哪個平台"]
    pages["hardware"]["paragraphs"] = [
        "五金和門鎖通常要看應用場景和圖紙。把場景、材質和表面要求寫進詢價，比只寫品名清楚。",
        "按圖討論時，測試要求一併寫上。沒有寫的標準，不會被當成已經承諾。",
    ]
    pages["hardware"]["highlights_title"] = "可以分開討論的子類"
    pages["hardware"]["highlights"] = [
        {"title": "精密五金與緊固件", "text": "配件和小型結構件。圖號或草圖請附上。"},
        {"title": "合金構件", "text": "按圖討論的金屬件。材質和表面處理寫在詢價裡。"},
        {"title": "智能門鎖", "text": "鎖具和配套五金。電子或軟件若要一起看，請另外註明。"},
        {"title": "建材配件", "text": "與門扇、櫃體或設備外殼相關的配件。"},
    ]
    pages["hardware"]["flow_title"] = "按圖定制與出口"
    pages["hardware"]["flow_kicker"] = "圖紙 → 材質表面 → 手板 → 生產驗貨 → 出口運輸 → 交付"
    pages["hardware"]["flow_kind"] = "drawing"
    pages["hardware"]["flow"] = [
        {"title": "應用與圖紙", "text": "從使用場景和圖紙或圖號開始，而不是只用品名。"},
        {"title": "確認材質與表面", "text": "材質、表面處理和測試要求寫進詢價。沒寫的標準不算承諾。"},
        {"title": "樣品或手板", "text": "需要打樣時先書面同意，不把每張單都當成必須打樣。"},
        {"title": "生產與驗貨", "text": "按已確認的圖紙排產，並在約定節點驗貨。"},
        {"title": "出口單證與運輸", "text": "單證、海運或空運寫進報價。"},
        {"title": "交付", "text": "交到約定地點。"},
    ]
    pages["hardware"]["checklist_title"] = "五金詢價清單"
    pages["hardware"]["checklist"] = ["應用場景", "圖紙或圖號", "材質與表面", "測試要求", "數量區間", "是否含電子或軟件"]
    pages["fpc"]["paragraphs"] = [
        "FPC 在這裡是貿易和技術討論：你提供圖檔或用途，我們一起看單面、雙面或多層是否對得上項目。",
        "本站不公布層數上限、線寬或工廠窗口，也不把這條線寫成自有產線。",
    ]
    pages["fpc"]["flow_title"] = "工程討論路徑"
    pages["fpc"]["flow_kicker"] = "圖檔 → 技術討論 → 確認 → 報價 → 打樣 → 量產討論"
    pages["fpc"]["flow_kind"] = "engineer"
    pages["fpc"]["flow"] = [
        {"title": "圖檔", "text": "從 Gerber、疊構，或至少層數與用途開始。沒有檔案也可以先用文字描述。"},
        {"title": "技術討論", "text": "一起看彎折、補強，以及要不要配整機或五金。這是貿易與技術服務，不是自有產線窗口。"},
        {"title": "確認資料", "text": "缺的檔案列出來。缺口不算已經確認，也不填層數上限或線寬。"},
        {"title": "報價", "text": "範圍和價格以書面為準。不寫認證、起訂量或交期。"},
        {"title": "打樣", "text": "書面同意後才安排樣品。"},
        {"title": "量產討論", "text": "量產條件另在訂單裡談，不在本頁預填。"},
    ]
    pages["fpc"]["checklist_title"] = "FPC 詢價資料"
    pages["fpc"]["checklist"] = ["單面、雙面或多層", "Gerber 或圖紙", "疊構與材料（如有）", "用途與彎折", "數量和現在是樣品還是量產", "要附的檢測文件", "是否與整機或五金一起評估"]


def _ecom_hant(pages):
    page = pages["ecommerce"]
    page["paragraphs"] = [
        "代運營可以只做開店和頁面，也可以把選品、廣告和內容寫進同一個範圍。沒寫進報價的工作，不算包含。",
        "下面三檔套餐沿用公開站的服務內容，用來對齊範圍。它們不保證銷量、GMV 或排名。",
    ]
    page["platforms"] = [
        {"title": "Amazon", "text": "適合把北美、歐洲或日本站點放進同一份範圍。", "points": ["開店與品牌備案", "Listing 與關鍵詞", "FBA 銜接", "站內廣告（若範圍包含）"]},
        {"title": "Shopee", "text": "東南亞與台灣的店鋪工作。", "points": ["店鋪裝修", "選品", "活動節奏", "物流銜接"]},
        {"title": "TikTok Shop", "text": "短視頻和直播要單獨寫進範圍。", "points": ["短視頻內容", "直播間安排", "海外內容合作", "不含直播時不會跟播"]},
        {"title": "品牌獨立站", "text": "Shopify 一類品牌站。", "points": ["建站", "基礎頁面", "搜尋與社交廣告（若範圍包含）", "頁面優化"]},
    ]
    page["include_label"] = "包含與不包含"
    page["points_label"] = "平台要點"
    page["packages_title"] = "三檔服務範圍"
    page["packages"] = [
        {"title": "基礎建站版", "fit": "已有產品，想先完成開店和上架。", "price": "定制報價", "items": ["Shopify 或獨立站搭建", "基礎 UI 裝修", "20 款產品上架與詳情頁", "不含廣告投放與引流", "不含網紅建聯與直播"]},
        {"title": "全案代運營版", "flag": "最受歡迎", "featured": True, "fit": "希望把約定範圍交給團隊跟進。", "price": "月度服務費", "items": ["包含基礎建站版全部", "深度選品與競品分析", "站內 PPC 全托管", "月度數據復盤", "專屬運營經理 1 對 1"]},
        {"title": "品牌出海定制版", "fit": "已有供應鏈，要做全球化 DTC。", "price": "定制方案", "items": ["包含全案代運營版全部", "海外 KOL 矩陣", "TikTok / IG 社媒內容全案", "海外直播間搭建與跟播"]},
    ]
    page["start_title"] = "如何開始"
    page["start"] = [
        {"title": "說明平台", "text": "新店或已有店，以及站點。"},
        {"title": "選範圍", "text": "對照三檔套餐，或寫下要增刪的項目。"},
        {"title": "書面確認", "text": "報價列出包含與不包含。不寫銷售承諾。"},
        {"title": "開工", "text": "權限和素材齊了再做頁面、廣告或內容。"},
    ]
    page["split_title"] = "分工"
    page["we_title"] = "我們負責"
    page["client_title"] = "你提供"
    page["we"] = ["按書面範圍開店、上架或運營", "列出缺的素材和權限", "月度復盤只描述已發生的工作"]
    page["client"] = ["店鋪主體與帳號", "產品資料和可公開素材", "廣告預算（若範圍包含廣告）"]
    page["faq_title"] = "代運營問題"
    page["faqs"] = [
        {"q": "店鋪歸誰？", "a": "歸客戶。我們不把店鋪註冊成自己的店。"},
        {"q": "保證銷量嗎？", "a": "不保證銷量或 GMV。套餐只說明要做的工作。"},
        {"q": "已有店鋪能接手嗎？", "a": "可以討論。請說明平台、站點和目前的問題。"},
    ]
    page["cta"] = "咨詢方案範圍"


def _hans(ui, pages):
    _hant(ui, pages)
    _nav(ui, "合作方式")
    ui["submit_note"] = "提交前可以先看隐私说明。我们以书面回复确认范围，不在此页承诺规格、认证、起订量或交期。"
    pages["thanks"]["preview_text"] = "字段检查已通过。如需书面回复，请同时写邮件到 Funstockhk@gmail.com。收集了哪些字段，见隐私说明。"
    pages["thanks"]["default_text"] = "如果你刚刚没有完成表单，代表这次没有留下询价。需要联系请写邮件到 Funstockhk@gmail.com。"
    # Convert the newly written Traditional blocks with a dedicated simplified overlay
    _hans_overlay(pages)


def _hans_overlay(pages):
    home = pages["home"]
    home["audiences_title"] = "适合哪些情况"
    home["audiences"] = [
        {"title": "海外买家找供应", "text": "要找消费电子、五金或配件，并希望寻源、验货和出口放在同一张桌子上。"},
        {"title": "品牌或工厂要开店", "text": "产品已有，想讨论 Amazon、Shopee、TikTok 或品牌站，先把范围说清楚。"},
        {"title": "需要方案讨论", "text": "FPC、结构或功能还未定，想先做技术讨论，再决定是否打样。"},
        {"title": "已有供应，要核对", "text": "供应商已找到，需要有人协助看样、验货或安排出口单证。"},
    ]
    home["window_title"] = "为什么放在香港"
    home["window"] = [
        "香港是物流和金融往来的窗口。询价、样品和单证可以在这里用中文或英文对齐，再连到产地和目的地市场。",
        "这只说明协调位置，不代表年限、客户数量或回复时长。那些数字不在本站列出。",
    ]
    home["you_label"] = "你提供"
    home["us_label"] = "我们做"
    home["trade_steps"] = [
        {"title": "寻源与打样", "text": "先对上市场和货，再看样品与初步报价。", "you": "目标市场、品类、数量区间。", "us": "按条件找源头并整理样品意见。"},
        {"title": "排产与验货", "text": "订单确认后才排产，并做中期与尾期验货。", "you": "确认后的规格与订单。", "us": "跟进排产，并在约定节点验货。"},
        {"title": "报关与物流", "text": "准备出口单证，安排海运或空运。", "you": "收货资料与贸易条款。", "us": "整理单证并对接承运。"},
        {"title": "交付", "text": "交到海外仓，或直接交给采购方。", "you": "仓储或收货安排。", "us": "跟到交付节点并书面确认。"},
    ]
    home["dtc_steps"] = [
        {"title": "开店与备案", "text": "协助 Amazon、Shopee 或 Shopify 的注册与品牌备案。", "you": "主体资料与目标站点。", "us": "按平台要求整理开店材料。"},
        {"title": "选品与页面", "text": "确定主推款，做详情页与关键词。", "you": "产品资料与卖点。", "us": "整理页面与关键词建议。"},
        {"title": "广告与内容", "text": "站内广告，加上短视频或达人内容。若方案不含这部分，就不会做。", "you": "预算与可公开的素材。", "us": "只做书面范围里列明的投放或内容。"},
        {"title": "复盘", "text": "按月看数据，再调整选品与投放。", "you": "后台权限与上月数据。", "us": "书面复盘，不把数字写成销售承诺。"},
    ]
    home["faq_title"] = "常见问题"
    home["faqs"] = [
        {"q": "起订量和交期为什么不写在网上？", "a": "每张单的规格不同。未列出的规格、认证、起订量与交期，以书面询价确认。"},
        {"q": "代运营是否保证销量？", "a": "不保证销量、GMV 或排名。书面范围只写要做的工作。"},
        {"q": "店铺归谁？", "a": "店铺主体归客户。我们按约定范围操作，不把店铺写成自己的资产。"},
        {"q": "已有店铺可以接手吗？", "a": "可以讨论。请说明平台、站点和目前卡在哪一步。"},
        {"q": "FPC 是自有产线吗？", "a": "本站把 FPC 写成贸易与技术讨论，不公布工厂能力数字，也不声称自有产线。"},
        {"q": "询价最少要附什么？", "a": "公司、品类、目标市场和数量区间。图档、认证要求和是否上架可以后补。"},
    ]
    home["detail_label"] = "详细流程：你提供／我们做"
    home["checklist_title"] = "询价时建议附上"
    home["checklist"] = ["品类：消费电子、五金门锁、FPC，或电商代运营。", "目标市场，以及货或店要去哪个平台。", "数量区间；不确定就选「尚未确定」。", "已知的认证或测试要求；没有就留空。", "图档、规格或卖点。没有档案也可以先用文字描述。"]
    about = pages["about"]
    about["paragraphs"] = [
        "趣仓有限公司（FUNSTOCK LIMITED）在香港做跨境贸易协调和技术服务。办公室在屯门工业中心。",
        "合作从询价开始：先确认需求，再书面报价，然后才执行和交付。未写进报价的项目，不当作已经包含。",
        "服务对象包括找供应的海外买家、要开店的品牌或工厂，以及需要 FPC 或五金方案讨论的团队。",
    ]
    about["lines_title"] = "四条业务线"
    about["lines"] = [
        {"title": "技术咨询与开发", "text": "消费电子、智能硬件和 FPC 的方案讨论与定制开发。"},
        {"title": "进出口贸易", "text": "寻源、验货、单证和国际运输的协调。"},
        {"title": "跨境电商代运营", "text": "Amazon、Shopee、TikTok 与品牌站的开店、页面和约定范围内的营销。"},
        {"title": "营销策划", "text": "围绕已确认的产品，讨论内容、广告和页面，不另报销售结果。"},
    ]
    about["collab_title"] = "合作怎么走"
    about["collab"] = [
        {"title": "询价", "text": "留下公司、品类、市场和数量区间。"},
        {"title": "确认需求", "text": "缺的规格、认证或档案会在回复里列出来。"},
        {"title": "报价", "text": "范围、价格和未包含项目以书面为准。"},
        {"title": "执行", "text": "只做报价里写明的寻源、开发、验货或运营工作。"},
        {"title": "交付", "text": "货交到约定地点，或把店铺工作交到约定节点。"},
    ]
    about["values_title"] = "诚信 · 专业 · 共赢"
    about["values"] = [
        {"title": "诚信", "text": "网上没写的数字就不写。规格和价格以书面确认。"},
        {"title": "专业", "text": "贸易单证、验货节点和店铺工作按约定范围做。"},
        {"title": "共赢", "text": "范围说清楚再开始，避免把未包含的工作当成承诺。"},
    ]
    pages["electronics"]["paragraphs"] = [
        "如果你要买穿戴、配件或音频产品，可以把用途、市场和数量区间写在同一封询价里。",
        "结构、功能或包装若要改，先说要改哪一点。是否打样，等书面确认后再定。",
    ]
    pages["electronics"]["highlights_title"] = "可以分开讨论的子类"
    pages["electronics"]["highlights"] = [
        {"title": "智能穿戴", "text": "手环、耳机等随身设备。可讨论结构、功能和包装，不在此列型号。"},
        {"title": "数码配件", "text": "充电、连接和手机周边。接口和包装要求请写进询价。"},
        {"title": "音频", "text": "耳机与音频成品。外观和包装可以一并说明。"},
        {"title": "上架", "text": "若同时要开店，请注明平台。代运营是否包含广告，看书面范围。"},
    ]
    pages["electronics"]["flow_title"] = "贸易采购路径"
    pages["electronics"]["flow_kicker"] = "需求 → 寻源打样 → 确认订单 → 验货 → 单证运输 → 交付"
    pages["electronics"]["flow_kind"] = "trade"
    pages["electronics"]["flow"] = [
        {"title": "需求", "text": "先写品类、目标市场和数量区间。认证要求知道就附上，不知道留空。"},
        {"title": "寻源／打样", "text": "按这个需求找源头。要改结构或包装时，先看样品再谈订单。"},
        {"title": "确认订单", "text": "规格和价格以书面订单为准，网页文字不是报价。"},
        {"title": "验货", "text": "中期与尾期验货只在约定的节点做。"},
        {"title": "单证与运输", "text": "出口单证、海运或空运写进报价，不另编交期。"},
        {"title": "交付", "text": "交到约定仓库或收货人。"},
    ]
    pages["electronics"]["checklist_title"] = "消费电子询价清单"
    pages["electronics"]["checklist"] = ["品类或用途", "目标市场", "数量区间", "认证或测试要求（没有就留空）", "是否定制", "是否要上架，以及哪个平台"]
    pages["hardware"]["paragraphs"] = [
        "五金和门锁通常要看应用场景和图纸。把场景、材质和表面要求写进询价，比只写品名清楚。",
        "按图讨论时，测试要求一并写上。没有写的标准，不会被当成已经承诺。",
    ]
    pages["hardware"]["highlights_title"] = "可以分开讨论的子类"
    pages["hardware"]["highlights"] = [
        {"title": "精密五金与紧固件", "text": "配件和小型结构件。图号或草图请附上。"},
        {"title": "合金构件", "text": "按图讨论的金属件。材质和表面处理写在询价里。"},
        {"title": "智能门锁", "text": "锁具和配套五金。电子或软件若要一起看，请另外注明。"},
        {"title": "建材配件", "text": "与门扇、柜体或设备外壳相关的配件。"},
    ]
    pages["hardware"]["flow_title"] = "按图定制与出口"
    pages["hardware"]["flow_kicker"] = "图纸 → 材质表面 → 手板 → 生产验货 → 出口运输 → 交付"
    pages["hardware"]["flow_kind"] = "drawing"
    pages["hardware"]["flow"] = [
        {"title": "应用与图纸", "text": "从使用场景和图纸或图号开始，而不是只用品名。"},
        {"title": "确认材质与表面", "text": "材质、表面处理和测试要求写进询价。没写的标准不算承诺。"},
        {"title": "样品或手板", "text": "需要打样时先书面同意，不把每张单都当成必须打样。"},
        {"title": "生产与验货", "text": "按已确认的图纸排产，并在约定节点验货。"},
        {"title": "出口单证与运输", "text": "单证、海运或空运写进报价。"},
        {"title": "交付", "text": "交到约定地点。"},
    ]
    pages["hardware"]["checklist_title"] = "五金询价清单"
    pages["hardware"]["checklist"] = ["应用场景", "图纸或图号", "材质与表面", "测试要求", "数量区间", "是否含电子或软件"]
    pages["fpc"]["paragraphs"] = [
        "FPC 在这里是贸易和技术讨论：你提供图档或用途，我们一起看单面、双面或多层是否对得上项目。",
        "本站不公布层数上限、线宽或工厂窗口，也不把这条线写成自有产线。",
    ]
    pages["fpc"]["flow_title"] = "工程讨论路径"
    pages["fpc"]["flow_kicker"] = "图档 → 技术讨论 → 确认 → 报价 → 打样 → 量产讨论"
    pages["fpc"]["flow_kind"] = "engineer"
    pages["fpc"]["flow"] = [
        {"title": "图档", "text": "从 Gerber、叠构，或至少层数与用途开始。没有档案也可以先用文字描述。"},
        {"title": "技术讨论", "text": "一起看弯折、补强，以及要不要配整机或五金。这是贸易与技术服务，不是自有产线窗口。"},
        {"title": "确认资料", "text": "缺的档案列出来。缺口不算已经确认，也不填层数上限或线宽。"},
        {"title": "报价", "text": "范围和价格以书面为准。不写认证、起订量或交期。"},
        {"title": "打样", "text": "书面同意后才安排样品。"},
        {"title": "量产讨论", "text": "量产条件另在订单里谈，不在本页预填。"},
    ]
    pages["fpc"]["checklist_title"] = "FPC 询价资料"
    pages["fpc"]["checklist"] = ["单面、双面或多层", "Gerber 或图纸", "叠构与材料（如有）", "用途与弯折", "数量和现在是样品还是量产", "要附的检测文件", "是否与整机或五金一起评估"]
    page = pages["ecommerce"]
    page["paragraphs"] = [
        "代运营可以只做开店和页面，也可以把选品、广告和内容写进同一个范围。没写进报价的工作，不算包含。",
        "下面三档套餐沿用公开站的服务内容，用来对齐范围。它们不保证销量、GMV 或排名。",
    ]
    page["platforms"] = [
        {"title": "Amazon", "text": "适合把北美、欧洲或日本站点放进同一份范围。", "points": ["开店与品牌备案", "Listing 与关键词", "FBA 衔接", "站内广告（若范围包含）"]},
        {"title": "Shopee", "text": "东南亚与台湾的店铺工作。", "points": ["店铺装修", "选品", "活动节奏", "物流衔接"]},
        {"title": "TikTok Shop", "text": "短视频和直播要单独写进范围。", "points": ["短视频内容", "直播间安排", "海外内容合作", "不含直播时不会跟播"]},
        {"title": "品牌独立站", "text": "Shopify 一类品牌站。", "points": ["建站", "基础页面", "搜索与社交广告（若范围包含）", "页面优化"]},
    ]
    page["include_label"] = "包含与不包含"
    page["points_label"] = "平台要点"
    page["packages_title"] = "三档服务范围"
    page["packages"] = [
        {"title": "基础建站版", "fit": "已有产品，想先完成开店和上架。", "price": "定制报价", "items": ["Shopify 或独立站搭建", "基础 UI 装修", "20 款产品上架与详情页", "不含广告投放与引流", "不含网红建联与直播"]},
        {"title": "全案代运营版", "flag": "最受欢迎", "featured": True, "fit": "希望把约定范围交给团队跟进。", "price": "月度服务费", "items": ["包含基础建站版全部", "深度选品与竞品分析", "站内 PPC 全托管", "月度数据复盘", "专属运营经理 1 对 1"]},
        {"title": "品牌出海定制版", "fit": "已有供应链，要做全球化 DTC。", "price": "定制方案", "items": ["包含全案代运营版全部", "海外 KOL 矩阵", "TikTok / IG 社媒内容全案", "海外直播间搭建与跟播"]},
    ]
    page["start_title"] = "如何开始"
    page["start"] = [
        {"title": "说明平台", "text": "新店或已有店，以及站点。"},
        {"title": "选范围", "text": "对照三档套餐，或写下要增删的项目。"},
        {"title": "书面确认", "text": "报价列出包含与不包含。不写销售承诺。"},
        {"title": "开工", "text": "权限和素材齐了再做页面、广告或内容。"},
    ]
    page["split_title"] = "分工"
    page["we_title"] = "我们负责"
    page["client_title"] = "你提供"
    page["we"] = ["按书面范围开店、上架或运营", "列出缺的素材和权限", "月度复盘只描述已发生的工作"]
    page["client"] = ["店铺主体与账号", "产品资料和可公开素材", "广告预算（若范围包含广告）"]
    page["faq_title"] = "代运营问题"
    page["faqs"] = [
        {"q": "店铺归谁？", "a": "归客户。我们不把店铺注册成自己的店。"},
        {"q": "保证销量吗？", "a": "不保证销量或 GMV。套餐只说明要做的工作。"},
        {"q": "已有店铺能接手吗？", "a": "可以讨论。请说明平台、站点和目前的问题。"},
    ]
    page["cta"] = "咨询方案范围"
    pages["cases"].update({
        "title": "合作方式｜趣仓有限公司",
        "description": "趣仓的合作方式分为贸易订单、定制开发和店铺代运营。真实客户案例会在素材确认后再刊登，本页没有客户名称或成效数字。",
        "h1": "合作方式",
        "lede": "这里说明常见的项目类型，不是客户案例。真实案例会在素材确认后再刊登。",
        "types": [
            {"title": "贸易订单", "text": "寻源、打样、验货、出口单证和交付。规格与价格在报价里写明。"},
            {"title": "定制开发", "text": "消费电子、五金或 FPC 的方案讨论。先确认要改的结构或功能，再决定打样。"},
            {"title": "店铺代运营", "text": "按套餐或书面范围做开店、页面和约定内的广告或内容。不保证销量。"},
        ],
        "note": "客户名称、项目结果和销售数字都不在本页。素材确认后才会另开案例。",
        "cta": "按这种方式开始询价",
    })
    pages["contact"]["prep_title"] = "询价时建议附上"
    pages["contact"]["prep"] = [
        {"title": "消费电子", "items": ["品类或用途", "目标市场", "数量区间", "已知认证要求", "是否要改结构或上架"]},
        {"title": "五金门锁", "items": ["应用场景", "图纸或图号", "材质与表面要求", "测试要求", "数量区间"]},
        {"title": "FPC", "items": ["单面、双面或多层", "Gerber 或叠构（如有）", "用途与弯折", "是否配整机", "数量与阶段"]},
        {"title": "电商代运营", "items": ["平台与站点", "新店或已有店", "想讨论的套餐", "现有素材", "不包含广告时请注明"]},
    ]
    pages["contact"]["after_title"] = "提交之后"
    pages["contact"]["after"] = [
        {"title": "收到询价", "text": "我们查看表单里的品类、市场和数量。"},
        {"title": "澄清缺口", "text": "缺的规格、档案或认证要求会在回复里问。"},
        {"title": "书面回复", "text": "报价或方案以书面为准。本页不写回复时限。"},
    ]


def _en(ui, pages):
    _nav(ui, "How we work")
    ui["submit_note"] = "Read the privacy notes before sending. We confirm scope in writing. This page does not promise specifications, certifications, MOQ, or lead times."
    pages["thanks"]["preview_text"] = "The field checks passed. If you want a written reply, also email Funstockhk@gmail.com. The privacy notes list what the form collects."
    pages["thanks"]["default_text"] = "If you did not just finish the form, no enquiry was left this time. Write to Funstockhk@gmail.com if you need us."
    home = pages["home"]
    home["you_label"] = "You provide"
    home["us_label"] = "We do"
    home["audiences_title"] = "Who this is for"
    home["audiences"] = [
        {"title": "Buyers looking for supply", "text": "You need electronics, hardware, or parts, and want sourcing, inspection, and export on one desk."},
        {"title": "Brands ready for a store", "text": "The product exists. You want Amazon, Shopee, TikTok, or a brand site, with the scope written down first."},
        {"title": "A scheme still open", "text": "FPC, structure, or function is not fixed. You want a technical discussion before any sample."},
        {"title": "Supply found, check needed", "text": "A supplier is already chosen. You want help reviewing samples, inspection, or export documents."},
    ]
    home["window_title"] = "Why Hong Kong"
    home["window"] = [
        "Hong Kong is a logistics and finance window. Enquiries, samples, and documents can be aligned here in Chinese or English, then linked to the factory and the destination.",
        "That describes the location only. Years in business, client counts, and response times are not listed on this site.",
    ]
    home["trade_steps"] = [
        {"title": "Source and sample", "text": "Match the goods to the market, then review samples and a first quote.", "you": "Market, category, and a quantity band.", "us": "Look for a source and comment on samples."},
        {"title": "Production and QC", "text": "Production starts after the order, with in-process and final inspection.", "you": "The confirmed specification and order.", "us": "Follow production and inspect at the agreed points."},
        {"title": "Customs and freight", "text": "Export documents, then sea or air.", "you": "Delivery details and trade terms.", "us": "Prepare documents and the carrier handoff."},
        {"title": "Handoff", "text": "Overseas warehouse, or straight to the buyer.", "you": "The warehouse or consignee.", "us": "Follow the handoff and confirm it in writing."},
    ]
    home["dtc_steps"] = [
        {"title": "Open the store", "text": "Help register Amazon, Shopee, or Shopify and file the brand.", "you": "The legal entity and the target site.", "us": "Assemble the registration pack the platform asks for."},
        {"title": "Listings", "text": "Choose the lead products, then pages and keywords.", "you": "Product facts and selling points.", "us": "Draft pages and keyword notes."},
        {"title": "Ads and content", "text": "On-site ads, plus short video or creators, only if the written scope includes them.", "you": "Budget and assets you can publish.", "us": "Only the ads or content named in the scope."},
        {"title": "Review", "text": "Look at the month’s numbers and adjust the mix.", "you": "Account access and last month’s figures.", "us": "A written review. Numbers are not a sales promise."},
    ]
    home["faq_title"] = "Questions"
    home["faqs"] = [
        {"q": "Why are MOQ and lead time not on the site?", "a": "Each order differs. Specifications, certifications, MOQ, and lead times that are not listed are confirmed in writing."},
        {"q": "Do store operations guarantee sales?", "a": "No sales, GMV, or ranking guarantee. The written scope lists the work only."},
        {"q": "Who owns the store?", "a": "You do. We work inside the agreed scope and do not treat the store as ours."},
        {"q": "Can you take an existing store?", "a": "Yes, we can discuss it. Name the platform, the site, and where it is stuck."},
        {"q": "Is FPC your own factory line?", "a": "Here FPC is a trade and technical discussion. We do not publish factory capability numbers or claim an owned line."},
        {"q": "What is the minimum to send?", "a": "Company, category, target market, and a quantity band. Drawings and certification notes can follow."},
    ]
    home["detail_label"] = "Step detail: you provide / we do"
    home["checklist_title"] = "Useful to attach"
    home["checklist"] = [
        "Category: electronics, hardware and locks, FPC, or store operations.",
        "Target market, and the platform if a store is involved.",
        "A quantity band, or “Not sure yet”.",
        "Any certification or test you already require. Leave it blank if none.",
        "A drawing, specification, or selling points. A written description is enough to start.",
    ]
    about = pages["about"]
    about["paragraphs"] = [
        "FUNSTOCK LIMITED (趣倉有限公司) coordinates cross-border trade and technical work from Hong Kong. The office is in Tuen Mun Industrial Centre.",
        "Work starts with an enquiry, then a confirmed brief, then a written quote, and only then execution and delivery. Anything absent from the quote is not included.",
        "That covers overseas buyers looking for supply, brands or factories opening stores, and teams that still need an FPC or hardware discussion.",
    ]
    about["lines_title"] = "Four lines of work"
    about["lines"] = [
        {"title": "Technical consulting", "text": "Scheme discussion and custom development for electronics, smart hardware, and FPC."},
        {"title": "Import and export", "text": "Sourcing, inspection, documents, and international freight."},
        {"title": "Store operations", "text": "Setup, pages, and the marketing named in scope for Amazon, Shopee, TikTok, and brand sites."},
        {"title": "Marketing planning", "text": "Content, ads, and pages around a confirmed product. Results are not part of the claim."},
    ]
    about["collab_title"] = "How a job moves"
    about["collab"] = [
        {"title": "Enquiry", "text": "Company, category, market, and a quantity band."},
        {"title": "Confirm the brief", "text": "Missing specifications, certificates, or files are listed in the reply."},
        {"title": "Quote", "text": "Scope, price, and exclusions are in writing."},
        {"title": "Execute", "text": "Only the sourcing, development, inspection, or store work named in the quote."},
        {"title": "Deliver", "text": "Goods to the agreed place, or store work to the agreed checkpoint."},
    ]
    about["values_title"] = "Integrity · Professionalism · Win-win"
    about["values"] = [
        {"title": "Integrity", "text": "Numbers that are not established are not published. Specification and price are confirmed in writing."},
        {"title": "Professionalism", "text": "Documents, inspection points, and store work follow the agreed scope."},
        {"title": "Win-win", "text": "The scope is clear before work starts, so unlisted tasks are not treated as promises."},
    ]
    pages["electronics"]["paragraphs"] = [
        "If you are buying wearables, accessories, or audio, put the job, the market, and a quantity band in one enquiry.",
        "If structure, function, or packaging must change, say which point changes. A sample waits for written confirmation.",
    ]
    pages["electronics"]["highlights_title"] = "Subcategories"
    pages["electronics"]["highlights"] = [
        {"title": "Wearables", "text": "Bands, earbuds, and similar devices. Structure, function, and packaging can be discussed. No model list here."},
        {"title": "Accessories", "text": "Charging, connectivity, and phone peripherals. Put interface and packaging notes in the enquiry."},
        {"title": "Audio", "text": "Headphones and finished audio. Appearance and packaging can be included."},
        {"title": "Listings", "text": "If a store is part of the job, name the platform. Ads are included only when the written scope says so."},
    ]
    pages["electronics"]["flow_title"] = "Trade procurement path"
    pages["electronics"]["flow_kicker"] = "Demand → source or sample → order → QC → documents and freight → delivery"
    pages["electronics"]["flow_kind"] = "trade"
    pages["electronics"]["flow"] = [
        {"title": "Demand", "text": "Start with category, target market, and a quantity band. Add a certification only if you already know it."},
        {"title": "Source or sample", "text": "We look for a source against that demand. A structure or packaging change is sampled before an order."},
        {"title": "Confirm the order", "text": "Specification and price are the written order. Page text is not a quote."},
        {"title": "QC", "text": "In-process and final inspection happen only at the agreed points."},
        {"title": "Documents and freight", "text": "Export documents, sea or air, are named in the quote. No lead time is published here."},
        {"title": "Delivery", "text": "To the agreed warehouse or consignee."},
    ]
    pages["electronics"]["checklist_title"] = "Electronics enquiry list"
    pages["electronics"]["checklist"] = ["Category or use", "Target market", "Quantity band", "Certification or test notes, or none", "Whether anything is custom", "Whether it will be listed, and on which platform"]
    pages["hardware"]["paragraphs"] = [
        "Hardware and locks usually depend on the application and the drawing. Put the scene, material, and finish in the enquiry.",
        "If you are working from a drawing, add the test requirements. A standard that is not written down is not a promise.",
    ]
    pages["hardware"]["highlights_title"] = "Subcategories"
    pages["hardware"]["highlights"] = [
        {"title": "Precision hardware", "text": "Parts and small structures. Attach a drawing number or a sketch."},
        {"title": "Alloy parts", "text": "Metal parts discussed against a drawing. Material and finish go in the enquiry."},
        {"title": "Smart locks", "text": "Locks and matching hardware. Say so if electronics or software should be reviewed too."},
        {"title": "Building fittings", "text": "Parts for a door, a cabinet, or an equipment housing."},
    ]
    pages["hardware"]["flow_title"] = "Drawing, then export"
    pages["hardware"]["flow_kicker"] = "Drawing → material and finish → prototype → production and QC → export freight → delivery"
    pages["hardware"]["flow_kind"] = "drawing"
    pages["hardware"]["flow"] = [
        {"title": "Application and drawing", "text": "Start from the use and the drawing or drawing number, not from a category name alone."},
        {"title": "Confirm material and finish", "text": "Material, surface finish, and tests go in the enquiry. An unstated standard is not a promise."},
        {"title": "Sample or prototype", "text": "A sample is made only after written agreement. Not every order needs one."},
        {"title": "Production and QC", "text": "Production follows the confirmed drawing, with inspection at the agreed points."},
        {"title": "Export documents and freight", "text": "Documents, sea or air, are in the quote."},
        {"title": "Delivery", "text": "To the agreed place."},
    ]
    pages["hardware"]["checklist_title"] = "Hardware enquiry list"
    pages["hardware"]["checklist"] = ["Application", "Drawing or drawing number", "Material and finish", "Test requirements", "Quantity band", "Whether electronics or software are included"]
    pages["fpc"]["paragraphs"] = [
        "FPC here is a trade and technical discussion. You send artwork or the job, and we look at whether single-sided, double-sided, or multilayer fits.",
        "This site does not publish layer limits, trace rules, or a factory window, and it does not claim an owned production line.",
    ]
    pages["fpc"]["flow_title"] = "Engineering discussion path"
    pages["fpc"]["flow_kicker"] = "Files → technical discussion → confirm → quote → sample → volume discussion"
    pages["fpc"]["flow_kind"] = "engineer"
    pages["fpc"]["flow"] = [
        {"title": "Files", "text": "Start from Gerber, a stack-up, or at least the layer count and the job. A written description is enough to open the discussion."},
        {"title": "Technical discussion", "text": "Review bend, stiffener, and whether the circuit must fit an assembly or hardware. This is a trade and technical service, not an owned factory window."},
        {"title": "Confirm the file set", "text": "Missing files are listed. A gap is not treated as confirmed, and no layer limit or trace width is filled in."},
        {"title": "Quote", "text": "Scope and price are in writing. Certifications, MOQ, and lead time are not stated here."},
        {"title": "Sample", "text": "A sample is arranged only after written agreement."},
        {"title": "Volume discussion", "text": "Volume terms are discussed on the order. They are not prefilled on this page."},
    ]
    pages["fpc"]["checklist_title"] = "FPC enquiry files"
    pages["fpc"]["checklist"] = ["Single-sided, double-sided, or multilayer", "Gerber or a drawing", "Stack-up and materials, if you have them", "Use and bend", "Quantity and whether this is a sample or production", "Test documents you need attached", "Whether the board is reviewed with the full product"]
    page = pages["ecommerce"]
    page["paragraphs"] = [
        "Operations can stop at opening a store and publishing pages, or include selection, ads, and content in one scope. Work that is not in the quote is not included.",
        "The three packages below follow the public service list so the scope is easy to compare. They do not guarantee sales, GMV, or rank.",
    ]
    page["platforms"] = [
        {"title": "Amazon", "text": "North America, Europe, or Japan can sit in one scope.", "points": ["Store opening and brand filing", "Listings and keywords", "FBA handoff", "On-site ads, if the scope includes them"]},
        {"title": "Shopee", "text": "Store work for Southeast Asia and Taiwan.", "points": ["Store design", "Selection", "Campaign rhythm", "Logistics handoff"]},
        {"title": "TikTok Shop", "text": "Short video and live selling are written into the scope on their own.", "points": ["Short-video content", "Live-room setup", "Overseas content partners", "No live follow-through unless it is included"]},
        {"title": "Brand sites", "text": "Shopify-style brand sites.", "points": ["Site setup", "Basic pages", "Search and social ads, if included", "Page updates"]},
    ]
    page["include_label"] = "Included and excluded"
    page["points_label"] = "Platform points"
    page["packages_title"] = "Three scopes"
    page["packages"] = [
        {"title": "Store setup", "fit": "You have a product and want the store and the first listings done.", "price": "Quoted for the job", "items": ["Shopify or another brand site", "Basic interface styling", "20 products listed with detail pages", "Does not include ads or traffic", "Does not include creator outreach or live selling"]},
        {"title": "Full operations", "flag": "Most discussed", "featured": True, "fit": "You want the agreed scope followed by a team.", "price": "Monthly service fee", "items": ["Everything in store setup", "Selection and competitor review", "On-site PPC handled for you", "A monthly data review", "One operations manager"]},
        {"title": "Brand export, custom", "fit": "You already have supply and want a global DTC scope.", "price": "Custom scope", "items": ["Everything in full operations", "An overseas creator roster", "TikTok and Instagram content", "An overseas live room, set up and followed"]},
    ]
    page["start_title"] = "How to start"
    page["start"] = [
        {"title": "Name the platform", "text": "A new store or an existing one, and the site."},
        {"title": "Pick the scope", "text": "Use one of the three packages, or list what to add or remove."},
        {"title": "Confirm in writing", "text": "The quote lists inclusions and exclusions. It does not promise sales."},
        {"title": "Start", "text": "Pages, ads, or content begin once access and assets are in place."},
    ]
    page["split_title"] = "Who does what"
    page["we_title"] = "We handle"
    page["client_title"] = "You provide"
    page["we"] = ["Store setup, listings, or operations inside the written scope", "A list of missing assets and access", "A monthly review of work already done"]
    page["client"] = ["The store entity and accounts", "Product facts and assets you can publish", "Ad budget, if ads are in scope"]
    page["faq_title"] = "Operations questions"
    page["faqs"] = [
        {"q": "Who owns the store?", "a": "You do. We do not register it as our store."},
        {"q": "Do you guarantee sales?", "a": "No sales or GMV guarantee. A package describes the work."},
        {"q": "Can you take an existing store?", "a": "Yes, we can discuss it. Name the platform, the site, and the current problem."},
    ]
    page["cta"] = "Ask about the scope"
    pages["cases"].update({
        "title": "How we work | FUNSTOCK LIMITED",
        "description": "FUNSTOCK groups work into trade orders, custom development, and store operations. Named client stories are published only after the material is confirmed. This page has no client names or results.",
        "kicker": "How we work",
        "h1": "How we work",
        "lede": "These are types of project, not client stories. Real cases are published only after the material is confirmed.",
        "types": [
            {"title": "Trade orders", "text": "Sourcing, samples, inspection, export documents, and delivery. Specification and price are in the quote."},
            {"title": "Custom development", "text": "A scheme discussion for electronics, hardware, or FPC. The change is confirmed before any sample."},
            {"title": "Store operations", "text": "Setup, pages, and the ads or content named in a package or a written scope. Sales are not guaranteed."},
        ],
        "note": "Client names, project results, and sales figures are not on this page. A case section opens only after material is confirmed.",
        "cta": "Start an enquiry on these terms",
    })
    pages["contact"]["prep_title"] = "What to attach"
    pages["contact"]["prep"] = [
        {"title": "Electronics", "items": ["Category or use", "Target market", "Quantity band", "Known certification needs", "Whether structure changes or a listing is required"]},
        {"title": "Hardware and locks", "items": ["Application", "Drawing or number", "Material and finish", "Test requirements", "Quantity band"]},
        {"title": "FPC", "items": ["Single, double, or multilayer", "Gerber or stack-up, if any", "Use and bend", "Whether it fits a full product", "Quantity and stage"]},
        {"title": "Store operations", "items": ["Platform and site", "New or existing store", "Which package to discuss", "Assets you already have", "Say if ads are excluded"]},
    ]
    pages["contact"]["after_title"] = "After you send"
    pages["contact"]["after"] = [
        {"title": "We read the enquiry", "text": "Category, market, and quantity come from the form."},
        {"title": "We list the gaps", "text": "Missing specifications, files, or certification notes are asked in the reply."},
        {"title": "We reply in writing", "text": "A quote or a scheme is in writing. This page states no response time."},
    ]
