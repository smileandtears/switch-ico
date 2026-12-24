extends SceneTree

func _init() -> void:
	var py := "C:/Users/Administrator/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
	var script := "C:/Users/Administrator/Documents/deepseek-harness/default-workspace/img2ico.py"
	var src := "C:/Users/Administrator/Desktop/素材/alice.jpg"
	var dst := "C:/Users/Administrator/Documents/deepseek-harness/default-workspace/test_alice.ico"

	var out: Array = []
	var code := OS.execute(py, [script, src, "-o", dst], out, true)
	print("convert exit=", code)
	print("".join(out))

	out.clear()
	var verify := "from PIL import Image; im=Image.open(r'" + dst + "'); print('format', im.format, 'sizes', sorted(im.info.get('sizes', [])))"
	code = OS.execute(py, ["-c", verify], out, true)
	print("verify exit=", code)
	print("".join(out))

	out.clear()
	code = OS.execute(py, [script, "--help"], out, true)
	print("help exit=", code)
	quit(0)
