import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

# 导入 basic-pitch 核心
from basic_pitch.inference import predict_and_save
from basic_pitch import ICASSP_2022_MODEL_PATH


class MidiConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MP3 → MIDI 转换器")
        self.root.geometry("550x500")
        self.root.resizable(False, False)

        # 变量
        self.input_path = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.getcwd())
        self.onset = tk.DoubleVar(value=0.5)
        self.frame = tk.DoubleVar(value=0.3)
        self.note_len = tk.IntVar(value=58)

        # 创建界面组件
        self._create_widgets()

    def _create_widgets(self):
        # 文件选择区域
        tk.Label(self.root, text="1️⃣ 选择音频文件", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(10, 0))
        frame_file = tk.Frame(self.root)
        frame_file.pack(pady=5, padx=20, fill="x")
        tk.Entry(frame_file, textvariable=self.input_path, width=45).pack(side="left", padx=(0, 5))
        tk.Button(frame_file, text="浏览", command=self._select_file).pack(side="left")

        # 参数设置区域
        tk.Label(self.root, text="2️⃣ 调整参数 (可保持默认)", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(15, 0))

        # onset_threshold
        frame1 = tk.Frame(self.root)
        frame1.pack(pady=5, padx=20, fill="x")
        tk.Label(frame1, text="起始检测阈值 (onset_threshold):", width=25, anchor="w").pack(side="left")
        scale1 = tk.Scale(frame1, from_=0.1, to=1.0, resolution=0.01, orient="horizontal",
                          variable=self.onset, length=250)
        scale1.pack(side="left", padx=10)
        self.onset_label = tk.Label(frame1, text="0.5")
        self.onset_label.pack(side="left")
        scale1.config(command=lambda v: self.onset_label.config(text=f"{float(v):.2f}"))

        # frame_threshold
        frame2 = tk.Frame(self.root)
        frame2.pack(pady=5, padx=20, fill="x")
        tk.Label(frame2, text="帧检测阈值 (frame_threshold):", width=25, anchor="w").pack(side="left")
        scale2 = tk.Scale(frame2, from_=0.1, to=1.0, resolution=0.01, orient="horizontal",
                          variable=self.frame, length=250)
        scale2.pack(side="left", padx=10)
        self.frame_label = tk.Label(frame2, text="0.3")
        self.frame_label.pack(side="left")
        scale2.config(command=lambda v: self.frame_label.config(text=f"{float(v):.2f}"))

        # minimum_note_length
        frame3 = tk.Frame(self.root)
        frame3.pack(pady=5, padx=20, fill="x")
        tk.Label(frame3, text="最小音符长度 (ms):", width=25, anchor="w").pack(side="left")
        scale3 = tk.Scale(frame3, from_=20, to=200, resolution=1, orient="horizontal",
                          variable=self.note_len, length=250)
        scale3.pack(side="left", padx=10)
        self.note_label = tk.Label(frame3, text="58")
        self.note_label.pack(side="left")
        scale3.config(command=lambda v: self.note_label.config(text=str(int(float(v)))))

        # 输出目录选择
        tk.Label(self.root, text="3️⃣ 选择输出文件夹", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(15, 0))
        frame_out = tk.Frame(self.root)
        frame_out.pack(pady=5, padx=20, fill="x")
        tk.Entry(frame_out, textvariable=self.output_dir, width=45).pack(side="left", padx=(0, 5))
        tk.Button(frame_out, text="浏览", command=self._select_output_dir).pack(side="left")

        # 转换按钮
        self.convert_btn = tk.Button(self.root, text="🚀 开始转换", font=("Arial", 12, "bold"),
                                     bg="#4CAF50", fg="white", command=self._start_conversion)
        self.convert_btn.pack(pady=25)

        # 状态栏
        self.status = tk.Label(self.root, text="就绪", relief="sunken", anchor="w", padx=10)
        self.status.pack(side="bottom", fill="x")

        # 进度条（转换时显示）
        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(side="bottom", fill="x", pady=(0, 5))

    def _select_file(self):
        path = filedialog.askopenfilename(
            title="选择音频文件",
            filetypes=[("音频文件", "*.mp3 *.wav *.flac *.m4a"), ("所有文件", "*.*")]
        )
        if path:
            self.input_path.set(path)

    def _select_output_dir(self):
        directory = filedialog.askdirectory(title="选择输出文件夹")
        if directory:
            self.output_dir.set(directory)

    def _start_conversion(self):
        # 检查输入
        in_file = self.input_path.get()
        if not in_file or not os.path.exists(in_file):
            messagebox.showerror("错误", "请先选择有效的音频文件")
            return

        out_dir = self.output_dir.get()
        if not os.path.exists(out_dir):
            try:
                os.makedirs(out_dir)
            except Exception as e:
                messagebox.showerror("错误", f"无法创建输出目录：{e}")
                return

        # 禁用按钮，显示进度条
        self.convert_btn.config(state="disabled", text="转换中...")
        self.progress.start(10)
        self.status.config(text="正在转换，请稍候（可能需要30~60秒）...")
        self.root.update()

        # 在后台线程执行转换，防止界面卡死
        thread = threading.Thread(target=self._run_conversion, args=(in_file, out_dir))
        thread.start()

    def _run_conversion(self, in_file, out_dir):
        try:
            # 调用 basic-pitch
            predict_and_save(
                [in_file],
                out_dir,
                save_midi=True,
                sonify_midi=False,
                save_model_outputs=False,
                save_notes=False,
                model_or_model_path=ICASSP_2022_MODEL_PATH,
                onset_threshold=self.onset.get(),
                frame_threshold=self.frame.get(),
                minimum_note_length=self.note_len.get()
            )
            # 成功
            self.root.after(0, self._conversion_success, in_file, out_dir)
        except Exception as e:
            self.root.after(0, self._conversion_error, str(e))

    def _conversion_success(self, in_file, out_dir):
        self.progress.stop()
        self.convert_btn.config(state="normal", text="🚀 开始转换")
        base = os.path.splitext(os.path.basename(in_file))[0]
        midi_path = os.path.join(out_dir, f"{base}.mid")
        self.status.config(text=f"✅ 转换成功！文件已保存至：{midi_path}")
        messagebox.showinfo("完成", f"MIDI 文件已生成\n{midi_path}")

    def _conversion_error(self, err_msg):
        self.progress.stop()
        self.convert_btn.config(state="normal", text="🚀 开始转换")
        self.status.config(text=f"❌ 转换失败：{err_msg}")
        messagebox.showerror("错误", f"转换失败\n{err_msg}")


if __name__ == "__main__":
    root = tk.Tk()
    app = MidiConverterApp(root)
    root.mainloop()