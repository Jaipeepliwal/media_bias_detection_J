'''
    This script passes all the necessary paths and calls required functions from YoutubeParser.py to scarpe information for videos. 
    After scraping, data is filtered for the specified dates.
'''

import logging
from YoutubeParser import YoutubeParser
import os
import pandas as pd


log_file = '../data/logs/The_Wire_News.log'
txt_file_name = '../data/video_id/The_Wire_News.txt'
output_dir_csv = "../data/video_info"

# Enter dates in yyyy-mm-dd format
start_date = '2024-04-19'
end_date = '2024-06-01'

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler(filename=log_file),
                        logging.StreamHandler()
                    ])
logger = logging.getLogger(__name__)

# Function to extract video ID from YouTube URL
def extract_video_id(url):
    if 'v=' in url:
        return url.split('v=')[1]
    elif '/' in url:
        return url.split('/')[-1]
    return None
    
def main():

    # Get the list of Video IDs
    with open(txt_file_name, 'r') as f:
       links = f.readlines()

    # Construct YouTube links
    youtube_links = []
    for link in links:
        link = link.strip()
        full_link = f'https://www.youtube.com/watch?v={link}'
        youtube_links.append(full_link)
        
    youtube_parser = YoutubeParser()

    # Path to store video information
    file = os.path.splitext(os.path.basename(txt_file_name))[0]
    csv_output_file = f"{file}.csv"

    print('## Data Scraping Started !')

    # Get information
    for idx, link in enumerate(youtube_links):
        logger.info(f"Processing link {idx + 1}/{len(youtube_links)}: {link}")

        try:
            info = youtube_parser.parse(url=link, output_dir_csv=output_dir_csv, csv_output_file=csv_output_file, log_file=log_file)
            if info is None:
                logger.error(f"Failed to scrape video information for URL: {link}")
            else:
                print(f"Video info for {link}: Saved.")
        
        except Exception as e:
            logger.error(f"Error processing URL {link}: {e}")
            logger.exception(f"Error traceback: {e}")

    print("## Data Scraped Successfully !")

    # Filtering data for specific dates

    output_file_path = output_dir_csv + '/' + csv_output_file

    df = pd.read_csv(output_file_path)
    # remove duplicates if present
    df = df.drop_duplicates(subset='url')
    df['publish_date'] = pd.to_datetime(df['publish_date'])
    filtered_df = df[(df['publish_date'] >= start_date) & (df['publish_date'] <= end_date)]
    filtered_df.to_csv(output_file_path, index=False, quoting=1)

    # removing out of date range video ids from txt file
    filtered_df.loc[:, 'video_id'] = filtered_df['url'].apply(extract_video_id)
    filtered_video_ids = filtered_df['video_id'].to_list()
    df.loc[:, 'video_id'] = df['url'].apply(extract_video_id)
    all_video_ids = df['video_id'].to_list()
    video_ids_out_of_range = list(set(all_video_ids) - set(filtered_video_ids))

    # Load the video IDs from the text file
    with open(txt_file_name, 'r') as file:
        video_ids = file.read().splitlines()

    remaining_video_ids = [video_id for video_id in video_ids if video_id not in video_ids_out_of_range]

    # Save the updated video IDs back to the text file
    with open(txt_file_name, 'w') as file:
        file.write('\n'.join(remaining_video_ids)) 

    print("## Data Filtered for Specific Dates !")

if __name__ == "__main__":
    main()
