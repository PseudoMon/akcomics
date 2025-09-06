import requests
import json
import glob
from pathvalidate import sanitize_filename
from jinja2 import Environment, FileSystemLoader
import urllib
import unidecode

def get_raw_chapters_data(comicid):
	baseurl = "https://arknights.global/api/resource/comic/details?index=1&size=9999&name={0}"
	url = baseurl.format(comicid)
	print("Getting data from: " + url)
	r = requests.get(url)
	rdata = r.json()
	chapters_data = rdata["data"]["rows"]

	return chapters_data

def get_id_filename(inputstring):
	comicid = inputstring.split("?name=")[1]

	filename = sanitize_filename(comicid.replace(":", ""))

	return (comicid, filename)

def dumpdata(jsondata, filename):
	print("Dumping data to " + filename);
	with open("comicsdata/" + filename + ".json", "w") as f:
		json.dump(jsondata, f)

def dumpdata_from_url(source):
	comic, filename = get_id_filename(source)
	chapters = get_raw_chapters_data(comic)

	for idx, chapter in enumerate(chapters):
		if (len(chapters) > 1):
			filename = f"{filename}-{idx + 1}"

		dumpdata(chapter, filename)

def load_existing(filename):
	with open("comicsdata/" + filename + ".json", "r") as f:
		jsondata = json.load(f)

	return jsondata

def get_clean_data():
	filelist = glob.glob("comicsdata/*")
	print("Filelist: ")
	print(filelist)
	alldata = []
	cleandatalist = []

	for filename in filelist:
		with open(filename, "r") as f:
			jsondata = json.load(f)
			alldata.append(jsondata)

	for rawdata in alldata:
		cleandata = { "name": rawdata["name"], "chapters": [] }
		existing = [samename for samename in cleandatalist if samename["name"] == rawdata["name"]]
		
		if len(existing) > 0:
			cleandata = existing[0]

		chapterdata = get_chapter_data(rawdata)
		cleandata["chapters"].append(chapterdata)
		cleandata["chapters"] = sorted(
			cleandata["chapters"], key=lambda x: x["chapternum"]
		)

		if len(existing) == 0:
			cleandatalist.append(cleandata)

	for comic in cleandatalist:
		comic["update"] = comic["chapters"][-1]["update"]

		for idx, chapter in enumerate(comic["chapters"]):
			chapter["url"] = get_filename(comic, idx)

	return cleandatalist

def get_chapter_data(rawdata):
	return { 
		"name": rawdata["detailsName"], 
		"description": rawdata["comicDescribe"],
		"chapternum": rawdata["chapter"],
		"pagelinks": rawdata["detailsContent"],
		"update": rawdata["update"],
	}

def create_index_page(cleandata):
	sorteddata = sorted(cleandata, key=lambda x: x["update"], reverse=True)

	environment = Environment(loader=FileSystemLoader("templates/"))
	template = environment.get_template("index.html")

	content = template.render(
	    comics=sorteddata
	)

	with open("results/index.html", "w") as file:
		file.write(content)

def create_chapter_page(comicdata, chapterdata):
	environment = Environment(loader=FileSystemLoader("templates/"))
	template = environment.get_template("single.html")

	chapters = comicdata["chapters"] if len(comicdata["chapters"]) > 1 else None

	content = template.render(
		chapterdata,
	    comic_name = comicdata["name"],
	    chapters = chapters
	)

	print("Creating page at " + chapterdata["url"])
	with open(f"results/{chapterdata['url']}.html", "w") as file:
		file.write(content)


def get_filename(comicdata, chapteridx):
	filename = comicdata["name"]\
		.replace(":", "")\
		.replace(",", "")\
		.replace("!", "")\
		.replace("'", "")\
		.replace("?", "")
	filename = urllib.parse.quote_plus(filename)
	filename = sanitize_filename(filename).lower()

	if chapteridx > 0:
		filename = filename + f"-{chapteridx + 1}" 

	print(filename)
	return filename

def create_chapter_pages(cleandata):
	cleandata = get_clean_data()
	for comic in cleandata:
		for chapter in comic["chapters"]:
			create_chapter_page(comic, chapter)

if __name__ == "__main__":
	alldata = get_clean_data()
	create_index_page(alldata)
	create_chapter_pages(alldata)

#dumpdata_from_url("https://www.arknights.global/comic?name=Prelude%20Suite:%20Keen-Edge,%20Silver%20Blade")

# filepath = "comicsdata/Prelude%20Suite-%20Keen-Edge,%20Silver%20Blade-2.json"
# chapter = {}
# with open(filepath, "r") as f:
# 	jsondata = json.load(f)
# 	chapter = get_chapter_data(jsondata)