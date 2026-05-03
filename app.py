from flask import Flask, request, render_template_string, send_from_directory
from waitress import serve
import os

# --- 必须先定义这个变量，否则会报 NameError ---
app = Flask(__name__)

SAVE_PATH = r'D:\website_tools\htdocs\My_Own_Websites' #仅为自己机器目录，可自行更换

@app.route('/')
def index():
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            return render_template_string(f.read())
    except:
        return "<h3>错误：在脚本旁边没找到 index.html 文件</h3>"

@app.route('/upload', methods=['POST'])
def upload():
    # 调试：看看请求头和收到的字段名
    print("\n--- 收到上传请求 ---")
    print(f"Content-Type: {request.content_type}")
    print(f"收到的文件字段: {list(request.files.keys())}")

    # 获取名为 'files' 的文件列表
    files = request.files.getlist("files")
    
    if not files or files[0].filename == '':
        return f"上传失败：后端没收到名为 'files' 的文件。字段列表: {list(request.files.keys())}", 400

    if not os.path.exists(SAVE_PATH): os.makedirs(SAVE_PATH)

    count = 0
    for f in files:
        if f.filename:
            target = os.path.join(SAVE_PATH, f.filename)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            f.save(target)
            count += 1
            
    return f"上传成功！已存入 {count} 个文件。"







@app.route('/files/', defaults={'req_path': ''})
@app.route('/files/<path:req_path>')
def list_files(req_path):
    # 1. 拼接绝对路径
    abs_path = os.path.join(SAVE_PATH, req_path)

    # 情况 A：路径不存在（必须有 return）
    if not os.path.exists(abs_path):
        return "该文件或文件夹不存在", 404

    # 情况 B：如果是文件夹（必须有 return）
    if os.path.isdir(abs_path):
        items = os.listdir(abs_path)
        # 生成动态链接，确保每一项都能点进去
        links = []
        for item in items:
            # 这里的链接要带上当前路径前缀
            link_path = os.path.join(req_path, item).replace("\\", "/") # 统一用斜杠
            links.append(f'<li><a href="/files/{link_path}">{item}</a></li>')
        
        parent = os.path.dirname(req_path).replace("\\", "/")
        return f"""
            <h3>当前位置: /{req_path}</h3>
            <a href="/files/{parent}">↑ 返回上一级</a>
            <ul>{''.join(links)}</ul>
        """

    # 情况 C：如果是文件（必须有 return）
    if os.path.isfile(abs_path):
        return send_from_directory(SAVE_PATH, req_path)

    # 兜底：万一出了什么奇怪的状况（必须有 return）
    return "未知错误", 500












if __name__ == '__main__':
    print("生产级服务器启动，监听 9999 端口...")
    # 用 serve 替代 app.run
    serve(app, host='0.0.0.0', port=9999)
