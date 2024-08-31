'''
    This script gets a given number of video ids for latest videos from a particular youtube channel and stores them in a txt file
'''

import scrapetube

# Get the videos from the specified YouTube channel 
channel_url = "https://www.youtube.com/@TheWireNews"
videos = scrapetube.get_channel(channel_url=channel_url, content_type='videos', sort_by='newest',limit=10000)

# Create a list to store the video IDs
video_ids = []

file_path = '../data/video_id/The_Wire_News.txt'
# Extract the video IDs and add them to the list
for video in videos:
    video_ids.append(video['videoId'])
    
    with open(file_path, "a") as file:
        file.write(video['videoId'] + "\n")