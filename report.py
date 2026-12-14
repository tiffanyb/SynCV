"""Optional legacy report. Invoked separately from PDF generation."""
import argparse
import json
import os
from pathlib import Path

from cv import CV, CandidatePublication
from csranking import top_tier_security, top_tier_crypto


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--allow-network", required=True, action="store_true")
    parser.add_argument("--append", action="store_true")
    args = parser.parse_args()
    cv = CV(str(args.pdf))
    cache = args.cache / (args.pdf.stem + ".json")
    cv.candidate = CandidatePublication.model_validate_json(cache.read_bytes())
    cv.extract_personal_information()
    cv.extract_citation_google_scholar()
    for venue in top_tier_security + top_tier_crypto:
        cv.count_venue(venue)
    row = cv.synthesize()
    if args.append:
        from googleapiclient.discovery import build
        from google.oauth2.service_account import Credentials
        credentials = Credentials.from_service_account_file(
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"],
            scopes=["https://www.googleapis.com/auth/spreadsheets"])
        service = build("sheets", "v4", credentials=credentials)
        service.spreadsheets().values().append(
            spreadsheetId=os.environ["SYNCV_SHEET_ID"],
            range=os.environ["SYNCV_RANGE"], valueInputOption="RAW",
            insertDataOption="INSERT_ROWS", body={"values": [row]}).execute()
    else:
        print(json.dumps(row))


if __name__ == "__main__":
    main()
