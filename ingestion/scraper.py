"""
Day 1 — BSE Scraper
Fetches filing metadata (PDF URLs) for all 8 companies from BSE India.
Saves a filings_index.json that the downloader reads.
"""

import requests, json, time, logging, sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.companies import COMPANIES, FILING_CATEGORIES

Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler("logs/scraper.log"), logging.StreamHandler()]
)
log = logging.getLogger(__name__)

BSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/",
    "Origin": "https://www.bseindia.com",
}
BSE_API_BASE = "https://api.bseindia.com/BseIndiaAPI/api"
BSE_PDF_BASE = "https://www.bseindia.com"
END_DATE   = datetime.now().strftime("%Y%m%d")
START_DATE = (datetime.now() - timedelta(days=730)).strftime("%Y%m%d")

FALLBACK_FILINGS = [
    {"ticker":"INFY","company_name":"Infosys","sector":"IT","bse_code":"500209","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-15","headline":"Annual Report 2023-24","pdf_url":"https://www.infosys.com/investors/reports-filings/annual-report/annual/Documents/infosys-ar-24.pdf","pdf_name":"infosys_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"TCS","company_name":"TCS","sector":"IT","bse_code":"532540","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-20","headline":"Annual Report 2023-24","pdf_url":"https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2023-24/ar/tcs-integrated-annual-report-2023-2024.pdf","pdf_name":"tcs_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"WIPRO","company_name":"Wipro","sector":"IT","bse_code":"507685","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-25","headline":"Annual Report 2023-24","pdf_url":"https://www.wipro.com/content/dam/nexus/en/investor-relations/docs/annual-report/wipro-annual-report-2023-24.pdf","pdf_name":"wipro_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"HCLTECH","company_name":"HCL Technologies","sector":"IT","bse_code":"532281","filing_type":"annual_report","category_name":"Annual Report","date":"2024-06-30","headline":"Annual Report 2023-24","pdf_url":"https://www.hcltech.com/sites/default/files/2024-07/annual-report-2023-24.pdf","pdf_name":"hcltech_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"HDFCBANK","company_name":"HDFC Bank","sector":"Banking","bse_code":"500180","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-01","headline":"Annual Report 2023-24","pdf_url":"https://www.hdfcbank.com/content/bbp/repositories/723fb80a-2dde-42a3-9793-7ae1be57c87f/?folderPath=/PDFs/Investor-Relations/Annual-Reports/2024/HDFC-Bank-Annual-Report-2023-24.pdf","pdf_name":"hdfcbank_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"ICICIBANK","company_name":"ICICI Bank","sector":"Banking","bse_code":"532174","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-05","headline":"Annual Report 2023-24","pdf_url":"https://www.icicibank.com/content/dam/icicibank/india/managed-assets/docs/investor/annual-report/2024/ICICI-Bank-Annual-Report-2023-24.pdf","pdf_name":"icicibank_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"SBIN","company_name":"SBI","sector":"Banking","bse_code":"500112","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-10","headline":"Annual Report 2023-24","pdf_url":"https://sbi.co.in/documents/16012/85821/ANNUAL+REPORT+2023-24.pdf","pdf_name":"sbi_ar_2024.pdf","local_path":None,"processed":False},
    {"ticker":"KOTAKBANK","company_name":"Kotak Mahindra Bank","sector":"Banking","bse_code":"500247","filing_type":"annual_report","category_name":"Annual Report","date":"2024-07-12","headline":"Annual Report 2023-24","pdf_url":"https://www.kotak.com/content/dam/Kotak/investor-relations/financial-result/annual-reports/kotak-mahindra-bank-annual-report-2023-24.pdf","pdf_name":"kotakbank_ar_2024.pdf","local_path":None,"processed":False},
]


def get_bse_session():
    session = requests.Session()
    session.headers.update(BSE_HEADERS)
    try:
        session.get("https://www.bseindia.com", timeout=15)
        log.info("BSE session established")
    except Exception as e:
        log.warning(f"BSE session warning: {e}")
    return session


def fetch_filings_for_company(session, ticker, company):
    bse_code, all_filings = company["bse_code"], []
    for category_key, category_name in FILING_CATEGORIES.items():
        url = (f"{BSE_API_BASE}/AnnSubCategoryGetData/w?pageno=1"
               f"&category={requests.utils.quote(category_name)}"
               f"&subcategory=-1&scripcode={bse_code}"
               f"&strdate={START_DATE}&enddate={END_DATE}&annexure=A")
        try:
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            announcements = resp.json().get("Table", []) or []
            for item in announcements[:6]:
                pdf_name = item.get("ATTACHMENTNAME", "")
                if not pdf_name:
                    continue
                all_filings.append({
                    "ticker": ticker, "company_name": company["name"],
                    "sector": company["sector"], "bse_code": bse_code,
                    "filing_type": category_key, "category_name": category_name,
                    "date": item.get("NEWS_DT", "")[:10],
                    "headline": item.get("NEWSSUB", ""),
                    "pdf_url": f"{BSE_PDF_BASE}/xml-data/corpfiling/AttachLive/{pdf_name}",
                    "pdf_name": pdf_name, "local_path": None, "processed": False,
                })
            log.info(f"  {ticker} | {category_name}: {len(announcements)} found")
            time.sleep(1.2)
        except Exception as e:
            log.error(f"  Error {ticker}/{category_name}: {e}")
    return all_filings


def run_scraper(use_fallback_if_empty=True):
    log.info("=" * 55)
    log.info("FinSight India — BSE Scraper")
    log.info("=" * 55)
    session = get_bse_session()
    all_filings = []
    for ticker, company in COMPANIES.items():
        log.info(f"\nScraping {ticker} ...")
        all_filings.extend(fetch_filings_for_company(session, ticker, company))
        time.sleep(2)

    covered = {f["ticker"] for f in all_filings}
    for fb in FALLBACK_FILINGS:
        if fb["ticker"] not in covered:
            all_filings.append(fb)

    if use_fallback_if_empty and len(all_filings) == 0:
        log.warning("BSE API returned nothing. Using full fallback set.")
        all_filings = FALLBACK_FILINGS

    Path("data").mkdir(exist_ok=True)
    with open("data/filings_index.json", "w") as f:
        json.dump(all_filings, f, indent=2, default=str)
    log.info(f"Index saved → data/filings_index.json ({len(all_filings)} filings)")
    return all_filings


if __name__ == "__main__":
    run_scraper()
