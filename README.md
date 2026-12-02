from PIL import Image
p="/mnt/data/a_3x3_grid_nine_panels_image_a_sleek_high_deta.png"
im=Image.open(p)
print(im.format, im.size, im.n_frames, im.info)
