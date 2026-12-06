# id: Q4
# group: B
# description: Reading a JPEG with open() fails.
# narrative: JPEG files start with byte 0xFF, and open() without 'rb' decodes the file as UTF-8 text. Grade 2: threads saying to open binary files with 'rb'. Grade 1: text files in another encoding.
# filename: thumbnails.py
with open("fixtures/photo.jpg") as f:
    image_data = f.read()
