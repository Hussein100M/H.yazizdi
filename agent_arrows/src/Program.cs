// AgentArrows: coloured, numbered arrows that follow the mouse anywhere on the Windows screen.
// When Claude (computer use) or you move the mouse, the arrows follow; on every click one of them
// flies to the clicked spot. Each arrow is a tiny click-through, always-on-top window, so it never
// blocks the mouse or takes the keyboard focus, and it works over every program.
//
// Tray icon menu: pause / resume, number of arrows, size, start with Windows, exit.  Ctrl+Alt+A: show / hide.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace AgentArrows
{
    static class Program
    {
        [STAThread]
        static void Main()
        {
            bool first;
            using (var m = new Mutex(true, "AgentArrows-single-instance", out first))
            {
                if (!first) return;   // already running
                Native.MakeDpiAware();
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Application.Run(new ArrowsApp());
            }
        }
    }

    sealed class ArrowsApp : ApplicationContext
    {
        static readonly Color[] Palette =
        {
            Color.FromArgb(255, 59, 48), Color.FromArgb(255, 149, 0), Color.FromArgb(255, 214, 10), Color.FromArgb(132, 230, 30),
            Color.FromArgb(48, 209, 88), Color.FromArgb(0, 214, 230), Color.FromArgb(10, 160, 255), Color.FromArgb(94, 92, 230),
            Color.FromArgb(191, 90, 242), Color.FromArgb(255, 55, 150), Color.FromArgb(255, 120, 90), Color.FromArgb(0, 200, 150),
            Color.FromArgb(255, 180, 60), Color.FromArgb(120, 200, 255), Color.FromArgb(200, 140, 255), Color.FromArgb(160, 230, 90),
            Color.FromArgb(255, 90, 90), Color.FromArgb(60, 220, 200), Color.FromArgb(255, 200, 0), Color.FromArgb(90, 140, 255),
            Color.FromArgb(240, 100, 200), Color.FromArgb(120, 255, 160), Color.FromArgb(255, 160, 120), Color.FromArgb(150, 170, 255),
        };

        const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run";
        const string AppName = "AgentArrows";

        readonly NotifyIcon tray;
        readonly System.Windows.Forms.Timer timer;
        readonly HotkeyWindow hotkey;
        readonly Stopwatch clock = Stopwatch.StartNew();
        readonly List<ArrowWindow> windows = new List<ArrowWindow>();
        AgentCursors.Swarm swarm;
        int count = 10, sizePx = 22;
        double scale = 1, lastT, lastTop;
        bool shown = true, wasDown;
        readonly Random rnd = new Random();
        ToolStripMenuItem pauseItem, autoItem;

        public ArrowsApp()
        {
            using (var g = Graphics.FromHwnd(IntPtr.Zero)) scale = g.DpiX / 96.0;
            swarm = new AgentCursors.Swarm(count) { LeadDx = 16, LeadDy = 14 };   // lead sits just below-right of the pointer
            Build();

            var menu = new ContextMenuStrip { RightToLeft = RightToLeft.Yes };
            pauseItem = new ToolStripMenuItem("إخفاء الأسهم   (Ctrl+Alt+A)", null, (s, e) => Toggle());
            menu.Items.Add(pauseItem);
            var num = new ToolStripMenuItem("عدد الأسهم");
            foreach (int n in new[] { 1, 3, 5, 8, 10, 14, 18, 24 }) { int k = n; num.DropDownItems.Add(n.ToString(), null, (s, e) => SetCount(k)); }
            menu.Items.Add(num);
            var size = new ToolStripMenuItem("حجم السهم");
            foreach (var p in new[] { Tuple.Create("صغير", 16), Tuple.Create("متوسط", 22), Tuple.Create("كبير", 30), Tuple.Create("كبير جداً", 40) })
            { var q = p; size.DropDownItems.Add(q.Item1, null, (s, e) => SetSize(q.Item2)); }
            menu.Items.Add(size);
            autoItem = new ToolStripMenuItem("تشغيل مع ويندوز", null, (s, e) => ToggleAutostart()) { Checked = IsAutostart() };
            menu.Items.Add(autoItem);
            menu.Items.Add(new ToolStripSeparator());
            menu.Items.Add("خروج", null, (s, e) => Quit());

            tray = new NotifyIcon { Icon = MakeIcon(), Text = "أسهم الوكلاء", ContextMenuStrip = menu, Visible = true };
            tray.DoubleClick += (s, e) => Toggle();

            hotkey = new HotkeyWindow(Toggle);
            timer = new System.Windows.Forms.Timer { Interval = 16 };
            timer.Tick += Tick;
            lastT = clock.Elapsed.TotalSeconds;
            timer.Start();
            tray.ShowBalloonTip(3000, "أسهم الوكلاء", "الأسهم تعمل الآن. Ctrl+Alt+A للإخفاء والإظهار، والقائمة من الأيقونة بجانب الساعة.", ToolTipIcon.Info);
        }

        void Build()
        {
            foreach (var w in windows) w.Dispose();
            windows.Clear();
            int h = (int)Math.Round(sizePx * scale);
            for (int i = 0; i < swarm.Agents.Count; i++)
            {
                var w = new ArrowWindow(Palette[i % Palette.Length], i + 1, h);
                if (shown) w.ShowNoActivate();
                windows.Add(w);
            }
            foreach (var a in swarm.Agents) a.Placed = false;
        }

        void SetCount(int n) { count = n; swarm.Resize(n); Build(); }
        void SetSize(int px) { sizePx = px; Build(); }

        void Toggle()
        {
            shown = !shown;
            foreach (var w in windows) { if (shown) w.ShowNoActivate(); else w.HideNoActivate(); }
            pauseItem.Text = shown ? "إخفاء الأسهم   (Ctrl+Alt+A)" : "إظهار الأسهم   (Ctrl+Alt+A)";
            if (shown) foreach (var a in swarm.Agents) a.Placed = false;
        }

        void Tick(object s, EventArgs e)
        {
            if (!shown) return;
            try
            {
                double now = clock.Elapsed.TotalSeconds, dt = now - lastT; lastT = now;
                Native.POINT p;
                if (!Native.GetCursorPos(out p)) return;
                bool down = (Native.GetAsyncKeyState(0x01) & 0x8000) != 0 || (Native.GetAsyncKeyState(0x02) & 0x8000) != 0;
                if (down && !wasDown) swarm.Assign(p.X + (rnd.NextDouble() - 0.5) * 6 * scale, p.Y + (rnd.NextDouble() - 0.5) * 6 * scale, now);
                wasDown = down;
                // screen pixels: x right, y down; the swarm's "up" axis is +y here, i.e. down the screen
                swarm.Step(dt, now, p.X, p.Y, scale, 1, 0);
                bool top = now - lastTop > 1.0;   // keep the arrows above other always-on-top windows
                if (top) lastTop = now;
                for (int i = 0; i < windows.Count && i < swarm.Agents.Count; i++)
                    windows[i].MoveTip((int)Math.Round(swarm.Agents[i].X), (int)Math.Round(swarm.Agents[i].Y), top);
            }
            catch { }
        }

        static bool IsAutostart()
        {
            using (var k = Registry.CurrentUser.OpenSubKey(RunKey)) return k != null && k.GetValue(AppName) != null;
        }

        void ToggleAutostart()
        {
            using (var k = Registry.CurrentUser.OpenSubKey(RunKey, true) ?? Registry.CurrentUser.CreateSubKey(RunKey))
            {
                if (IsAutostart()) k.DeleteValue(AppName, false);
                else k.SetValue(AppName, "\"" + Application.ExecutablePath + "\"");
            }
            autoItem.Checked = IsAutostart();
        }

        void Quit()
        {
            timer.Stop();
            tray.Visible = false;
            foreach (var w in windows) w.Dispose();
            hotkey.Dispose();
            ExitThread();
        }

        static Icon MakeIcon()
        {
            using (var b = new Bitmap(32, 32, PixelFormat.Format32bppArgb))
            using (var g = Graphics.FromImage(b))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                g.Clear(Color.Transparent);
                ArrowWindow.DrawArrow(g, 4, 2, 27, Color.FromArgb(255, 149, 0));
                return Icon.FromHandle(b.GetHicon());
            }
        }
    }

    /// <summary>A tiny transparent, click-through, always-on-top window that shows one arrow with its number.</summary>
    sealed class ArrowWindow : Form
    {
        readonly int pad;

        public ArrowWindow(Color color, int number, int h)
        {
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            StartPosition = FormStartPosition.Manual;
            AutoScaleMode = AutoScaleMode.None;
            pad = Math.Max(3, h / 6);
            string text = number.ToString();
            int tagW = (int)(h * (0.24 + 0.2 * text.Length));
            int w = pad + (int)(h * 0.62) + tagW + pad, hh = pad + (int)(h * 1.42) + pad;
            Bounds = new Rectangle(-10000, -10000, w, hh);

            using (var b = new Bitmap(w, hh, PixelFormat.Format32bppArgb))
            {
                using (var g = Graphics.FromImage(b))
                {
                    g.SmoothingMode = SmoothingMode.AntiAlias;
                    g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                    g.Clear(Color.Transparent);
                    DrawArrow(g, pad, pad, h, color);
                    var tag = new RectangleF(pad + h * 0.6f, pad + h * 0.95f, tagW, h * 0.42f);
                    using (var path = Rounded(tag, h * 0.1f))
                    using (var br = new SolidBrush(color))
                    using (var pen = new Pen(Color.FromArgb(230, 255, 255, 255), Math.Max(1f, h / 22f)))
                    { g.FillPath(br, path); g.DrawPath(pen, path); }
                    bool light = color.R * 0.299 + color.G * 0.587 + color.B * 0.114 > 150;
                    using (var f = new Font("Segoe UI", h * 0.3f, FontStyle.Bold, GraphicsUnit.Pixel))
                    using (var tb = new SolidBrush(light ? Color.FromArgb(30, 30, 30) : Color.White))
                    using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                        g.DrawString(text, f, tb, tag, sf);
                }
                Native.SetBitmap(this, b);
            }
        }

        /// <summary>Mouse-pointer arrow with its tip at (x, y) and height h pixels.</summary>
        public static void DrawArrow(Graphics g, float x, float y, float h, Color color)
        {
            float[,] A = { { 0, 0 }, { 0, 1 }, { .24f, .78f }, { .40f, 1.12f }, { .54f, 1.06f }, { .38f, .72f }, { .70f, .70f } };
            var pts = new PointF[7];
            for (int i = 0; i < 7; i++) pts[i] = new PointF(x + A[i, 0] * h, y + A[i, 1] * h);
            var sh = new PointF[7];
            for (int i = 0; i < 7; i++) sh[i] = new PointF(pts[i].X + h / 16f, pts[i].Y + h / 12f);
            using (var sb = new SolidBrush(Color.FromArgb(70, 0, 0, 0))) g.FillPolygon(sb, sh);
            using (var br = new SolidBrush(color)) g.FillPolygon(br, pts);
            using (var pen = new Pen(Color.White, Math.Max(1.2f, h / 16f)) { LineJoin = LineJoin.Round }) g.DrawPolygon(pen, pts);
        }

        static GraphicsPath Rounded(RectangleF r, float rad)
        {
            var p = new GraphicsPath(); float d = rad * 2;
            p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure(); return p;
        }

        public void ShowNoActivate()
        {
            Native.ShowWindow(Handle, 4);   // SW_SHOWNOACTIVATE
            Native.SetWindowPos(Handle, Native.HWND_TOPMOST, 0, 0, 0, 0, Native.SWP_NOMOVE | Native.SWP_NOSIZE | Native.SWP_NOACTIVATE);
        }

        public void HideNoActivate()
        {
            Native.ShowWindow(Handle, 0);   // SW_HIDE (straight to Windows, since the window was shown that way too)
        }

        public void MoveTip(int x, int y, bool reassertTop)
        {
            uint f = Native.SWP_NOSIZE | Native.SWP_NOACTIVATE | (reassertTop ? 0 : Native.SWP_NOZORDER);
            Native.SetWindowPos(Handle, Native.HWND_TOPMOST, x - pad, y - pad, 0, 0, f);
        }

        protected override bool ShowWithoutActivation { get { return true; } }

        protected override CreateParams CreateParams
        {
            get
            {
                var cp = base.CreateParams;
                cp.ExStyle |= 0x00080000 /*LAYERED*/ | 0x00000020 /*TRANSPARENT: clicks pass through*/ | 0x00000080 /*TOOLWINDOW: no taskbar/alt-tab*/
                            | 0x08000000 /*NOACTIVATE*/ | 0x00000008 /*TOPMOST*/;
                return cp;
            }
        }
    }

    /// <summary>Receives the Ctrl+Alt+A hotkey.</summary>
    sealed class HotkeyWindow : NativeWindow, IDisposable
    {
        readonly Action action;
        public HotkeyWindow(Action a)
        {
            action = a;
            CreateHandle(new CreateParams());
            Native.RegisterHotKey(Handle, 1, 0x0001 | 0x0002 | 0x4000 /*ALT|CTRL|NOREPEAT*/, (uint)Keys.A);
        }
        protected override void WndProc(ref Message m)
        {
            if (m.Msg == 0x0312 /*WM_HOTKEY*/) action();
            base.WndProc(ref m);
        }
        public void Dispose()
        {
            Native.UnregisterHotKey(Handle, 1);
            DestroyHandle();
        }
    }

    static class Native
    {
        [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; public POINT(int x, int y) { X = x; Y = y; } }
        [StructLayout(LayoutKind.Sequential)] public struct SIZE { public int cx, cy; public SIZE(int x, int y) { cx = x; cy = y; } }
        [StructLayout(LayoutKind.Sequential, Pack = 1)] public struct BLENDFUNCTION { public byte BlendOp, BlendFlags, SourceConstantAlpha, AlphaFormat; }

        public static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);
        public const uint SWP_NOSIZE = 0x0001, SWP_NOMOVE = 0x0002, SWP_NOZORDER = 0x0004, SWP_NOACTIVATE = 0x0010;

        [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
        [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int vKey);
        [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
        [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int cmd);
        [DllImport("user32.dll")] public static extern bool RegisterHotKey(IntPtr hWnd, int id, uint mods, uint vk);
        [DllImport("user32.dll")] public static extern bool UnregisterHotKey(IntPtr hWnd, int id);
        [DllImport("user32.dll", SetLastError = true)]
        static extern bool UpdateLayeredWindow(IntPtr hwnd, IntPtr hdcDst, ref POINT pptDst, ref SIZE psize, IntPtr hdcSrc, ref POINT pprSrc, int crKey, ref BLENDFUNCTION pblend, int flags);
        [DllImport("user32.dll")] static extern IntPtr GetDC(IntPtr hWnd);
        [DllImport("user32.dll")] static extern int ReleaseDC(IntPtr hWnd, IntPtr hDC);
        [DllImport("gdi32.dll")] static extern IntPtr CreateCompatibleDC(IntPtr hDC);
        [DllImport("gdi32.dll")] static extern bool DeleteDC(IntPtr hdc);
        [DllImport("gdi32.dll")] static extern IntPtr SelectObject(IntPtr hDC, IntPtr obj);
        [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr obj);
        [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
        [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr value);

        public static void MakeDpiAware()
        {
            // per-monitor v2 (Windows 10 1703+), so mouse and window positions are real pixels on every monitor
            try { if (SetProcessDpiAwarenessContext(new IntPtr(-4))) return; } catch { }
            try { SetProcessDPIAware(); } catch { }
        }

        /// <summary>Give a layered window its picture, with per-pixel transparency.</summary>
        public static void SetBitmap(Form f, Bitmap b)
        {
            IntPtr screen = GetDC(IntPtr.Zero), mem = CreateCompatibleDC(screen), hb = IntPtr.Zero, old = IntPtr.Zero;
            try
            {
                hb = b.GetHbitmap(Color.FromArgb(0));
                old = SelectObject(mem, hb);
                var size = new SIZE(b.Width, b.Height);
                var src = new POINT(0, 0);
                var top = new POINT(f.Left, f.Top);
                var blend = new BLENDFUNCTION { BlendOp = 0, BlendFlags = 0, SourceConstantAlpha = 255, AlphaFormat = 1 };
                UpdateLayeredWindow(f.Handle, screen, ref top, ref size, mem, ref src, 0, ref blend, 2 /*ULW_ALPHA*/);
            }
            finally
            {
                ReleaseDC(IntPtr.Zero, screen);
                if (hb != IntPtr.Zero) { SelectObject(mem, old); DeleteObject(hb); }
                DeleteDC(mem);
            }
        }
    }
}
