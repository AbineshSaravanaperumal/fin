import os
import json
from pathlib import Path

# Setup directories
Path("data/pdfs").mkdir(parents=True, exist_ok=True)
Path("data/parsed").mkdir(parents=True, exist_ok=True)
Path("data/chunks").mkdir(parents=True, exist_ok=True)

# Load existing index if it exists, or create fallback
INDEX_PATH = Path("data/filings_index.json")
if INDEX_PATH.exists():
    with open(INDEX_PATH) as f:
        filings = json.load(f)
else:
    # Use fallback structure
    filings = [
        {"ticker":"INFY","company_name":"Infosys","sector":"IT","bse_code":"500209","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-15","headline":"Annual Report 2023-24","pdf_url":"https://www.infosys.com/investors/reports-filings/annual-report/annual/Documents/infosys-ar-24.pdf","pdf_name":"infosys_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"TCS","company_name":"TCS","sector":"IT","bse_code":"532540","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-20","headline":"Annual Report 2023-24","pdf_url":"https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/ar/tcs-integrated-annual-report-2023-2024.pdf","pdf_name":"tcs_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"WIPRO","company_name":"Wipro","sector":"IT","bse_code":"507685","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-25","headline":"Annual Report 2023-24","pdf_url":"https://www.wipro.com/content/dam/nexus/en/investor-relations/docs/annual-report/wipro-annual-report-2023-24.pdf","pdf_name":"wipro_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"HCLTECH","company_name":"HCL Technologies","sector":"IT","bse_code":"532281","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-30","headline":"Annual Report 2023-24","pdf_url":"https://www.hcltech.com/sites/default/files/2024-07/annual-report-2023-24.pdf","pdf_name":"hcltech_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"HDFCBANK","company_name":"HDFC Bank","sector":"Banking","bse_code":"500180","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-01","headline":"Annual Report 2023-24","pdf_url":"https://www.hdfcbank.com/content/bbp/repositories/723fb80a-2dde-42a3-9793-7ae1be57c87f/?folderPath=/PDFs/Investor-Relations/Annual-Reports/2024/HDFC-Bank-Annual-Report-2023-24.pdf","pdf_name":"hdfcbank_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"ICICIBANK","company_name":"ICICI Bank","sector":"Banking","bse_code":"532174","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-05","headline":"Annual Report 2023-24","pdf_url":"https://www.icicibank.com/content/dam/icicibank/india/managed-assets/docs/investor/annual-report/2024/ICICI-Bank-Annual-Report-2023-24.pdf","pdf_name":"icicibank_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"SBIN","company_name":"SBI","sector":"Banking","bse_code":"500112","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-10","headline":"Annual Report 2023-24","pdf_url":"https://sbi.co.in/documents/16012/85821/ANNUAL+REPORT+2023-24.pdf","pdf_name":"sbi_ar_2024.pdf","local_path":None,"processed":False},
        {"ticker":"KOTAKBANK","company_name":"Kotak Mahindra Bank","sector":"Banking","bse_code":"500247","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-12","headline":"Annual Report 2023-24","pdf_url":"https://www.kotak.com/content/dam/Kotak/investor-relations/financial-result/annual-reports/kotak-mahindra-bank-annual-report-2023-24.pdf","pdf_name":"kotakbank_ar_2024.pdf","local_path":None,"processed":False},
    ]

# Detailed company content templates
COMPANY_TEXTS = {
    "INFY": [
        "Infosys delivered a solid performance in FY24 with revenue growth of 4.7% in constant currency. Operating margin stood at 20.7%, reflecting our execution efficiency. Free cash flow was robust at $2.4 billion. We are seeing strong momentum in our digital services, which now constitute 62% of total revenue. Our client relationships continue to deepen, with 40 clients in the $100 million+ bracket. Our financial highlights show resilience despite macroeconomic challenges.",
        "Our AI-first offering, Infosys Topaz, is gaining significant traction. We have integrated Generative AI capabilities across our service lines and are currently working on over 150 GenAI projects for clients globally. We have trained over 100,000 employees on generative AI technologies. Our collaboration with global ecosystem partners is expanding our market reach. General AI adoption has become a cornerstone of our future strategy.",
        "Talent metrics and human resources: Total headcount at the end of the year was 317,240. Attrition rate for the fiscal year declined significantly to 12.6% from 20.9% in the previous year, showing the success of our employee engagement programs. We continue to invest in upskilling and career development pathways for our global workforce. We are committed to fostering a diverse and inclusive environment."
    ],
    "TCS": [
        "TCS reported a resilient performance for the fiscal year, with revenue reaching $29.08 billion, a growth of 6.8% in constant currency. Our operating margin was industry-leading at 24.6%. Net income grew by 9.2% to $5.5 billion. We saw strong deal momentum throughout the year, with our order book or Total Contract Value (TCV) hitting an all-time high of $42.7 billion. TCS continues to lead in financial metrics and stability.",
        "Our Generative AI business pipeline has grown to over $900 million. We are actively executing GenAI projects across BFSI, retail, and manufacturing sectors. Our platforms, including TCS BaNCS and ignio, continue to see strong adoption. We have trained more than 350,000 employees in AI and GenAI skills, making us one of the largest AI-ready workforces globally. This technology drive is supporting robust client acquisitions.",
        "Human capital and employee retention: TCS ended the year with 601,546 employees. Attrition rate fell to 12.5% in IT services, indicating strong employee satisfaction. We remain committed to hiring fresh talent and developing leadership from within. Our employee retention rates remain the highest in the industry, which helps stabilize project delivery."
    ],
    "WIPRO": [
        "Wipro reported a total revenue of $10.8 billion for the fiscal year, a decrease of 3.8% in constant currency, reflecting macroeconomic headwinds. Operating margin was 16.4%, down 60 basis points. Net profit was $1.34 billion, down by 7.1%. Capco and Rizing integrations continue to progress, adding value to our financial consulting capabilities. The market conditions remained tough throughout the fiscal period.",
        "We are accelerating our investments in AI. Under our Wipro ai360 initiative, we have committed $1 billion to advance AI capabilities. We have launched the Wipro Enterprise AI platform to help clients build and deploy custom LLMs. Over 220,000 employees have been trained on AI fundamentals. Technology and automation investments are designed to yield long-term benefits.",
        "Workforce metrics: Wipro ended the year with 234,054 employees. Attrition rate fell to 14.2% from 19.4% in the prior year. We are focusing on restructuring our delivery organization and increasing utilization rates to improve margins in the coming quarters. Employee upskilling remains a core strategic pillar."
    ],
    "HCLTECH": [
        "HCL Technologies delivered a strong performance, with revenue growing 5.4% in constant currency to $13.3 billion. Operating margin (EBIT margin) was 18.5%, within our guided range. Net profit grew by 5.7% to $1.9 billion, driven by strong growth in our software and services businesses. Financial highlights include healthy cash flow conversion and return ratios.",
        "We secured record deal wins of $9.76 billion TCV, a growth of 10% YoY. Our software division, HCL Software, grew by 4.2%. Generative AI solutions are being actively integrated, with over 100 client engagements currently underway. We have trained 80,000 employees on AI tools. Digital engineering and cloud migration remain major drivers of client spending.",
        "Human capital: Total headcount was 227,481. Attrition rate declined to 12.8% from 19.5% in the prior year. Our localization efforts in key markets like the US, Europe, and Australia continue to expand, enhancing our local client delivery capabilities and employee satisfaction levels."
    ],
    "HDFCBANK": [
        "Following the historic merger of HDFC Limited into HDFC Bank, the combined entity has shown robust growth. Net Interest Income (NII) for the fiscal year stood at Rs. 98,420 crore, representing a growth of 24.5%. Net profit rose to Rs. 60,810 crore. Net Interest Margin (NIM) for the merged entity was stable at 3.4%. Return on Assets (RoA) remained strong at 1.95%. The balance sheet shows solid integration synergy.",
        "Asset quality remained exceptionally resilient. Gross Non-Performing Assets (Gross NPA) ratio was 1.24%, and Net NPA ratio was 0.33% at the end of the fiscal year. Provision Coverage Ratio (PCR) stood at 73.5%. The credit cost for the year was 0.42%, reflecting conservative underwriting standards. Slippages were well controlled despite the scale of the combined book.",
        "Deposits grew by 26.4% to reach Rs. 23.8 lakh crore, led by robust retail mobilization. CASA (Current Account Saving Account) ratio stood at 38.2%. The loan book expanded by 57.4% post-merger to Rs. 25.1 lakh crore, driven by strong growth in retail, MSME, and corporate segments. Capital Adequacy Ratio (CAR) was comfortable at 18.8%."
    ],
    "ICICIBANK": [
        "ICICI Bank delivered a strong performance with Net Interest Income (NII) growing by 18.2% to Rs. 74,306 crore. Net profit grew by 22.9% to Rs. 40,888 crore. Net Interest Margin (NIM) was robust at 4.53% for the fiscal year, compared to 4.48% in the previous year. Return on Assets (RoA) reached an outstanding 2.36%. Operating efficiency improved, leading to a lower cost-to-income ratio.",
        "Our asset quality improved significantly. Gross NPA ratio decreased to 2.16% as of March 31, 2024, from 2.81% in the previous year. Net NPA ratio was 0.42%, down from 0.48%. Provision Coverage Ratio on non-performing assets was 80.3%. Slippages remained under control at Rs. 14,230 crore, showing strong credit underwriting.",
        "Total deposits increased by 19.6% to Rs. 14.1 lakh crore, with CASA ratio at 42.2%. The domestic loan book grew by 16.8% to Rs. 11.5 lakh crore, driven by retail and business banking. Our digital initiatives continue to scale, with 88% of all transactions conducted digitally. Capital Adequacy Ratio (CAR) was 16.3%."
    ],
    "SBIN": [
        "State Bank of India (SBI) recorded a historic net profit of Rs. 61,077 crore, representing a growth of 20.6% year-on-year. Net Interest Income (NII) increased by 15.4% to Rs. 1,45,980 crore. Net Interest Margin (NIM) was 3.28% for domestic operations. Return on Assets (RoA) stood at 1.04%. Credit growth was strong across all segments.",
        "Asset quality parameters improved significantly. Gross NPA ratio declined by 54 bps to 2.24% at the end of the year. Net NPA ratio decreased to 0.57%. Provision Coverage Ratio (PCR) stood at 75.6%. Credit costs declined to an all-time low of 0.28%. Recoveries and upgrades also supported the bottom line.",
        "Total deposits of the bank grew by 11.1% to Rs. 49.3 lakh crore, with CASA ratio at 41.1%. Advances grew by 15.2% to Rs. 35.0 lakh crore, retail loans showing a growth of 14.7%. YONO, our digital banking platform, now has over 70 million registered users, accounting for 65% of new savings accounts opened. Capital Adequacy Ratio (CAR) was 13.86%."
    ],
    "KOTAKBANK": [
        "Kotak Mahindra Bank reported a Net Interest Income (NII) of Rs. 25,980 crore, showing a growth of 21.2%. Net profit increased by 26.3% to Rs. 13,782 crore. Net Interest Margin (NIM) remained the highest in the banking sector at 5.28%. Return on Assets (RoA) stood at 2.45%. Operating profit grew steadily, driven by fee income and net interest spread.",
        "Asset quality remained strong. Gross NPA ratio stood at 1.39% as of March 31, 2024, compared to 1.78% in the previous year. Net NPA ratio was 0.34%, down from 0.37%. Provision Coverage Ratio was 76.1%. Slippages for the year were Rs. 4,120 crore. Asset quality continues to be a key differentiator.",
        "Deposits grew by 24.1% to reach Rs. 4.8 lakh crore, with CASA ratio at 45.5%. Total advances rose by 20.8% to Rs. 3.9 lakh crore. Digital banking platforms drove 95% of savings account acquisitions and 82% of credit card sales. Capital Adequacy Ratio was comfortable at 20.5%."
    ]
}

# Create mock parsed JSON files and dummy PDFs
for filing in filings:
    ticker = filing["ticker"]
    pdf_dir = Path("data/pdfs") / ticker
    pdf_dir.mkdir(parents=True, exist_ok=True)
    
    # Touch dummy PDF file
    dummy_pdf_path = pdf_dir / filing["pdf_name"]
    with open(dummy_pdf_path, "wb") as pf:
        pf.write(b"%PDF-1.4 mock pdf content")
        
    filing["local_path"] = str(dummy_pdf_path)
    
    # Generate parsed text structure
    parsed_filename = f"{dummy_pdf_path.stem}.json"
    parsed_path = Path("data/parsed") / parsed_filename
    
    pages = []
    full_text_list = COMPANY_TEXTS[ticker]
    for idx, text in enumerate(full_text_list):
        pages.append({
            "page": idx + 1,
            "text": text,
            "char_count": len(text)
        })
    
    parsed_data = {
        "ticker": filing["ticker"],
        "company_name": filing["company_name"],
        "sector": filing["sector"],
        "filing_type": filing["filing_type"],
        "date": filing["date"],
        "source_pdf": str(dummy_pdf_path),
        "full_text": "\n\n".join(full_text_list),
        "page_texts": pages,
        "total_pages": len(pages),
        "char_count": len("\n\n".join(full_text_list))
    }
    
    with open(parsed_path, "w", encoding="utf-8") as pf:
        json.dump(parsed_data, pf, indent=2, ensure_ascii=False)
        
    filing["parsed_path"] = str(parsed_path)
    filing["processed"] = True

# Save the updated index file
with open(INDEX_PATH, "w") as f:
    json.dump(filings, f, indent=2)

print("Mock parsed filings and dummy PDFs generated successfully.")
