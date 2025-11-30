import os
from pyunpack import Archive

target_folder = "/Users/jonathancocks/PycharmProjects/vimmDownloader/roms/wii"

allfiles = os.listdir(target_folder)
files = []
for f in allfiles:
    if f.endswith(".zip") or f.endswith(".7z"):
        files.append(f)

print("Found {} files to unpack".format(len(files)))

for ix, f in enumerate(files):
    print("Unpacking {} ({}/{})...".format(f, ix+1, len(files)))
    a = Archive(os.path.join(target_folder, f))
    a.extractall(target_folder)
    os.remove(os.path.join(target_folder, f))
    print("Done")