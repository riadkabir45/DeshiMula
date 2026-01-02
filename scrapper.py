#!/bin/env python3
import os
from lxml import html
from lxml.cssselect import CSSSelector
import pandas as pd

def processBlocks(blocks):
    for block in blocks:
        try:
            title = CSSSelector("div > div:nth-child(1) > div.d-flex.flex-wrap.align-items-center > span.company-name")(block)[0].text_content().strip()
            post = CSSSelector("div > div:nth-child(1) > div.post-title")(block)[0].text_content().strip()
            badge = CSSSelector("div > div:nth-child(1) > div.d-flex.flex-wrap.align-items-center > div.badge.soft.d-flex.align-items-center")(block)[0].text_content().strip()
            posRate = CSSSelector("div > div:nth-child(2) > div > div:nth-child(2) > span.ms-2.mt-1")(block)[0].text_content().strip()
            negRate = CSSSelector("div > div:nth-child(2) > div > div:nth-child(3) > span.ms-2")(block)[0].text_content().strip()
            return {
                "Company": title,
                "Badge": badge,
                "Positive Rate": posRate,
                "Negative Rate": negRate,
                "Post": post
            }
        except Exception as e:
            print(f"E: Extracting data: {e}")

def ProcessAll():
    df = pd.DataFrame(columns=["Company", "Badge", "Positive Rate", "Negative Rate", "Post"])
    
    for file in os.listdir("downloaded_pages"):
        print(f"I: Processing file: {file}")
        with open(f"downloaded_pages/{file}", "r", encoding="utf-8") as reader:
            content = reader.read()
            
            tree = html.fromstring(content)

            blocks = CSSSelector("body > div.container.main > main > div > div")(tree)

            for block in blocks:
                data = processBlocks([block])
                if data:
                    df = df._append(data, ignore_index=True)

    df.to_csv("processed_data.csv", index=False)

if __name__ == "__main__":
    ProcessAll()