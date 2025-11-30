import requests
from bs4 import BeautifulSoup, SoupStrainer
import os
import argparse
from urllib.parse import unquote

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--system", required=True)
    parser.add_argument("-o", "--output_folder", default="/Users/jonathancocks/PycharmProjects/vimmDownloader/roms")
    args = parser.parse_args()
    return args

system_map = { "n64": {"base_url": "https://myrient.erista.me/files/No-Intro/Nintendo%20-%20Nintendo%2064%20(BigEndian)/", "extension": ".zip"},
               "snes": {"base_url": "https://myrient.erista.me/files/No-Intro/Nintendo%20-%20Super%20Nintendo%20Entertainment%20System/", "extension":".zip"},
               "nes": {"base_url": "https://myrient.erista.me/files/No-Intro/Nintendo%20-%20Nintendo%20Entertainment%20System%20(Headered)/","extension": ".zip"},
               "gba": "https://myrient.erista.me/files/No-Intro/Nintendo%20-%20Game%20Boy%20Advance/",
               "gamecube": {"base_url": "https://myrient.erista.me/files/Redump/Nintendo%20-%20GameCube%20-%20NKit%20RVZ%20[zstd-19-128k]/", "extension": ".zip"},
               "wii": "https://myrient.erista.me/files/Redump/Nintendo%20-%20Wii%20-%20NKit%20RVZ%20[zstd-19-128k]/",
               "mastersystem": {"base_url": "https://myrient.erista.me/files/No-Intro/Sega%20-%20Master%20System%20-%20Mark%20III/", "extension": ".zip"},
               "genesis": {"base_url": "https://myrient.erista.me/files/No-Intro/Sega%20-%20Mega%20Drive%20-%20Genesis/", "extension": ".zip"},
               "gamegear": "https://myrient.erista.me/files/No-Intro/Sega%20-%20Game%20Gear/",
               "sega32x": "https://myrient.erista.me/files/No-Intro/Sega%20-%2032X/",
               "dreamcast": "https://myrient.erista.me/files/Redump/Sega%20-%20Dreamcast/",
               "saturn": "https://myrient.erista.me/files/Redump/Sega%20-%20Saturn/",
               "xbox": "https://myrient.erista.me/files/Redump/Microsoft%20-%20Xbox/",
               "xbox360": "https://myrient.erista.me/files/No-Intro/Unofficial%20-%20Microsoft%20-%20Xbox%20360%20(Title%20Updates)/",
               "psx": {"base_url": "https://myrient.erista.me/files/Redump/Sony%20-%20PlayStation/", "extension": ".zip"}
                   }

# Note: check nopaystation.com for Sony games

def filter_function(url_name: str, system:str):
    name = unquote(url_name)
    # todo: multi disc filtering, europe/aus only for psx

    if system == "nes" or system == "snes" or system == "psx":
        if list(name).count("(") == 1 and ("(USA" in name):
            return True
        else:
            return False
    elif system == "gamecube":
        if "(USA" in name:
            if list(name).count("(") == 1 or "(Disc" in name:
                return True
            else:
                return False
        else:
            return False
    elif system == "genesis":
        if list(name).count("(") == 1 and ("USA" in name or "World" in name or "Europe" in name):
            return True
        else:
            return False
    elif system == "n64":
        if (list(name).count("(") == 1 and ("USA" in name or "World" in name or "Europe" in name)) \
            or (list(name).count("(") == 2 and "(En" in name):
            return True
        else:
            return False
    else:
        return True

def download_url(url, save_path, chunk_size=128):
    r = requests.get(url, stream=True)
    with open(save_path, 'wb') as fd:
        for chunk in r.iter_content(chunk_size=chunk_size):
            fd.write(chunk)

def get_links(html, extension_type, system):
    links = []
    for link in BeautifulSoup(html, 'html.parser', parse_only=SoupStrainer('a')):
        if link.has_attr('href'):
            if extension_type in link["href"]:
                if filter_function(link["href"], system):
                    links.append(link["href"])
    return links

if __name__ == "__main__":
    args = parse_args()
    system = args.system.lower()
    folder = args.output_folder


    if system not in system_map.keys():
        raise Exception("System not found: {}".format(system))

    subfolder = os.path.join(folder, system)

    if not os.path.exists(subfolder):
        os.makedirs(subfolder)

    base_url = system_map[system]["base_url"]
    extension_type = system_map[system]["extension"]
    response = requests.get(base_url)
    response.raise_for_status()

    links = get_links(response.text, extension_type, system)
    print("Processing {}".format(system))
    print("Starting download of {} files".format(len(links)))
    for n, l in enumerate(links):
        url = os.path.join(base_url, l)
        fn = unquote(l)
        savepath = os.path.join(subfolder, fn)
        if not os.path.exists(savepath):
            print("Fetching file: {}".format(fn))
            download_url(url, savepath)
        else:
            print("File {} found, skipping".format(fn))




