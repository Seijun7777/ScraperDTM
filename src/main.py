from curl_cffi import requests
from bs4 import BeautifulSoup
from datetime import date
import json

def checkGrant(data):
    try:
        return "None" if data[1].find("span").text.strip() == "Grand soni" or "-" in data[1].find("span").text.strip()[-1] else data[1].find("span").text.strip()
    except:
        return data[1].text.strip()

def main():
    # To get all regions
    result = []

    # request
    req2region = requests.get("https://my.uzbmb.uz/university/1")
    soup2region = BeautifulSoup(req2region.content, "lxml")

    for chunk in soup2region.find("section", class_="bd-university-list-wrapper").find_all("div")[:-1]:
        for url in chunk.find_all("a"):

            # Here Parsing the all Universities
            req2pagination = requests.get(f"https://my.uzbmb.uz{url.get('href')}")
            soup2pagination = BeautifulSoup(req2pagination.content, "lxml")

            # Pagination
            try:
                pagination = len(soup2pagination.find("ul", class_="pagination").find_all("li"))-1
            except:
                pagination = 1

            for i in range(1, pagination):
                req2university = requests.get(f"https://my.uzbmb.uz{url.get('href')}?page={i}")
                soup2university = BeautifulSoup(req2university.content, "lxml")

                for secChunkBlock in soup2university.find_all("div", class_="card_box"):
                    # Buffered datas
                    buffer1 = secChunkBlock.find("div", class_="d-grid gap-2").find("div", class_="bd-accordion-table-body").find_all("div", class_="col")
                    try:
                        buffer2 = secChunkBlock.find("div", class_="d-grid gap-2 mt-1").find("div", class_="bd-accordion-table-body d-none").find_all("div")
                        buffer3 = secChunkBlock.find("div", class_="d-grid gap-2 mt-1").find_all("div", class_="bd-accordion-table-body")[1].find_all("div")
                    except:
                        buffer2 = []
                        buffer3 = []

                    # Recording datas to array
                    result.append(
                        {
                            "Title" : secChunkBlock.find("button", class_="accordion-button collapsed").find("div").find("div").text,
                            "Mode" : secChunkBlock.find("button", class_="accordion-button collapsed").find("div").find_all("div")[1].find_all("span")[0].text,
                            "Language" : secChunkBlock.find("button", class_="accordion-button collapsed").find("div").find_all("div")[1].find_all("span")[1].text,

                            "Contract amount" : "None" if "-" in buffer1[0].find("span").text.strip() else buffer1[0].find("span").text.strip(),
                            "Grant" : checkGrant(buffer1),
                            "Contract number" : "None" if "-" in buffer1[2].find("span").text.strip() else buffer1[2].find("span").text.strip(),
                            "Subjects" : {
                                "Subject 1": buffer1[3].text[5:],
                                "Subject 2": buffer1[4].text[5:],
                            },

                            "Pass Score Grant" : {
                                buffer2[i].text.strip().replace("\n                                ", "$").split("$")[0] : buffer2[i].text.strip().replace("\n                                ", "$").split("$")[1] for i in range(1, len(buffer2))
                            },

                            "Pass Score Contract" : [
                                buffer3[i].text.strip().replace("\n                                ", " ") for i in range(1, len(buffer3))
                            ]
                        }
                    )

                print(f"[COLLECTED] https://my.uzbmb.uz{url.get('href')}?page={i}")
    print(f"\n[!] All data collected!")

    # Recording datas to JSON file
    with open(f"ScraperDTM/Data_{date.today()}.json", 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    main()