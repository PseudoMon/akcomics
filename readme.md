# what is this
Hypergry/ph made some really nice free-to-read comics for Arknights. Y/ostar is the one translating and releasing the global, English-language version; their translation is pretty good and the lettering excellent and the art they provided is HD as hell, which is cool, but the website they use to display it *suck ass*. 

I found the API to fetch images and data for the comic, so I spent half a business day speedrunning making these script and the website to display those comics in a more reasonable manner. All the code here is handwritten, baby, it's been so long since I did this. That was fun.

This is where all the source code is. [You can read the actual result here](https://pseudomon.net/akcomics). It's not very pretty but I only have half a day to do this so ehhh.

# how to update when there's a new chapter
This note is mainly for myself ok
```
> python
>> import manhua
>> manhua.dumpdata_from_url("url to the comic in arknights.global goes here")
>> exit()
> python manhua.py
```  

# please don't sue me
please don't tell yostar I made this. it's not like they have ads on their website, so it shouldn't matter whether you read it here or in their website, but I don't want my tool to get taken down.   
