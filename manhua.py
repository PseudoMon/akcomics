import requests
import json
import glob
from pathvalidate import sanitize_filename
from jinja2 import Environment, FileSystemLoader

def get_chapters_data(comicid):
	baseurl = "https://arknights.global/api/resource/comic/details?index=1&size=9999&name={0}"
	url = baseurl.format(comicid)
	print("Getting data from: " + url)
	r = requests.get(url)
	rdata = r.json()
	chapters_data = rdata["data"]["rows"]

	return chapters_data

def get_id_filename(inputstring):
	comicid = inputstring.split("?name=")[1]

	filename = sanitize_filename(comicid.replace(":", "-"))

	return (comicid, filename)

def dumpdata(jsondata, filename):
	print("Dumping data to " + filename);
	with open("comicsdata/" + filename + ".json", "w") as f:
		json.dump(jsondata, f)

def dumpdata_from_url(source):
	comic, filename = get_id_filename(source)
	chapters = get_chapters_data(comic)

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

		if len(existing) == 0:
			cleandatalist.append(cleandata)

	return cleandatalist

def get_chapter_data(rawdata):
	return { 
		"name": rawdata["detailsName"], 
		"description": rawdata["comicDescribe"],
		"pagelinks": rawdata["detailsContent"]
	}

def create_index_page():
	alldata = get_clean_data()

	environment = Environment(loader=FileSystemLoader("templates/"))
	template = environment.get_template("index.html")

	content = template.render(
	    comics=alldata
	)

	with open("results/index.html", "w") as file:
		file.write(content)

#dumpdata_from_url("https://www.arknights.global/comic?name=Prelude%20Suite:%20Keen-Edge,%20Silver%20Blade")

filepath = "comicsdata/Prelude%20Suite-%20Keen-Edge,%20Silver%20Blade-2.json"
chapter = {}
with open(filepath, "r") as f:
	jsondata = json.load(f)
	chapter = get_chapter_data(jsondata)

environment = Environment(loader=FileSystemLoader("templates/"))
template = environment.get_template("single.html")

content = template.render(
	chapter,
    comic_name = "Prelude Suite: Keen-Edge, Silver Blade",
)

with open("results/singletest.html", "w") as file:
	file.write(content)


