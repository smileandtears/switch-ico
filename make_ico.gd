extends SceneTree

func _init() -> void:
	var src_path := "C:/Users/Administrator/Desktop/素材/alice.jpg"
	var dst_path := "C:/Users/Administrator/Desktop/素材/alice.ico"

	var src := Image.new()
	var err := src.load(src_path)
	if err != OK:
		print("ERROR: failed to load source image: ", err)
		quit(1)
		return
	print("Source: %dx%d format=%d" % [src.get_width(), src.get_height(), src.get_format()])
	src.convert(Image.FORMAT_RGBA8)

	var sw := src.get_width()
	var sh := src.get_height()
	var sizes := [16, 32, 48, 64, 128, 256]
	var pngs: Array = []
	for s in sizes:
		# preserve aspect ratio: fit inside s x s, pad transparent to square
		var long_side: int = sw if sw > sh else sh
		var scale: float = float(s) / float(long_side)
		var nw: int = maxi(1, int(round(float(sw) * scale)))
		var nh: int = maxi(1, int(round(float(sh) * scale)))
		var resized: Image = src.duplicate()
		resized.resize(nw, nh, Image.INTERPOLATE_LANCZOS)
		var canvas := Image.create(s, s, false, Image.FORMAT_RGBA8)
		canvas.fill(Color(0, 0, 0, 0))
		canvas.blit_rect(resized, Rect2i(0, 0, nw, nh), Vector2i((s - nw) / 2, (s - nh) / 2))
		var buf := canvas.save_png_to_buffer()
		pngs.append(buf)
		print("size %d -> %dx%d content, %d bytes" % [s, nw, nh, buf.size()])

	var f := FileAccess.open(dst_path, FileAccess.WRITE)
	if f == null:
		print("ERROR: cannot write destination: ", FileAccess.get_open_error())
		quit(1)
		return

	f.store_16(0)
	f.store_16(1)
	f.store_16(sizes.size())

	var offset := 6 + 16 * sizes.size()
	for i in sizes.size():
		var s: int = sizes[i]
		var png: PackedByteArray = pngs[i]
		f.store_8(0 if s == 256 else s)
		f.store_8(0 if s == 256 else s)
		f.store_8(0)
		f.store_8(0)
		f.store_16(1)
		f.store_16(32)
		f.store_32(png.size())
		f.store_32(offset)
		offset += png.size()
	for i in pngs.size():
		f.store_buffer(pngs[i])
	f.close()
	print("Wrote: ", dst_path)
	quit(0)
