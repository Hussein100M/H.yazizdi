// AgentCursors for AutoCAD 2021-2024: coloured, numbered arrows that follow the mouse
// while you work, and fly to each new element as it is drawn (by you, a script or an AI).
// They are temporary graphics only: nothing is added to the drawing.
//
// Commands:  AGON  start   AGOFF  stop   AGNUM  number of arrows   AGSIZE  arrow size in pixels
using System;
using System.Collections.Generic;
using Autodesk.AutoCAD.ApplicationServices;
using Autodesk.AutoCAD.DatabaseServices;
using Autodesk.AutoCAD.EditorInput;
using Autodesk.AutoCAD.Geometry;
using Autodesk.AutoCAD.GraphicsInterface;
using Autodesk.AutoCAD.Runtime;
using AcApp = Autodesk.AutoCAD.ApplicationServices.Core.Application;
using Polyline = Autodesk.AutoCAD.DatabaseServices.Polyline;

[assembly: ExtensionApplication(typeof(AgentCursors.App))]
[assembly: CommandClass(typeof(AgentCursors.Commands))]

namespace AgentCursors
{
    public sealed class App : IExtensionApplication
    {
        public void Initialize()
        {
            AcApp.Idle += StartOnce;
        }

        static void StartOnce(object sender, EventArgs e)
        {
            if (AcApp.DocumentManager.MdiActiveDocument == null) return;
            AcApp.Idle -= StartOnce;
            Controller.Start();
            Controller.Say("\nAgentCursors: arrows are on. AGOFF to stop, AGON to start, AGNUM for how many, AGSIZE for size.");
        }

        public void Terminate()
        {
            try { Controller.Stop(); } catch { }
        }
    }

    public sealed class Commands
    {
        [CommandMethod("AGON")]
        public void On() { Controller.Start(); Controller.Say("\nAgent arrows on."); }

        [CommandMethod("AGOFF")]
        public void Off() { Controller.Stop(); Controller.Say("\nAgent arrows off."); }

        [CommandMethod("AGNUM")]
        public void Num()
        {
            var ed = AcApp.DocumentManager.MdiActiveDocument.Editor;
            var o = new PromptIntegerOptions("\nNumber of arrows (1-24)") { LowerLimit = 1, UpperLimit = 24, DefaultValue = Controller.Count, UseDefaultValue = true };
            var r = ed.GetInteger(o);
            if (r.Status == PromptStatus.OK) Controller.SetCount(r.Value);
        }

        [CommandMethod("AGSIZE")]
        public void Size()
        {
            var ed = AcApp.DocumentManager.MdiActiveDocument.Editor;
            var o = new PromptIntegerOptions("\nArrow height in screen pixels (8-80)") { LowerLimit = 8, UpperLimit = 80, DefaultValue = (int)Controller.SizePx, UseDefaultValue = true };
            var r = ed.GetInteger(o);
            if (r.Status == PromptStatus.OK) Controller.SizePx = r.Value;
        }
    }

    static class Controller
    {
        public static int Count = 10;
        public static double SizePx = 22;

        static Swarm swarm;
        static readonly List<Glyph> glyphs = new List<Glyph>();
        static System.Windows.Forms.Timer timer;
        static Document doc;
        static bool running, haveCursor;
        static Point3d cursor;
        static readonly Queue<Point3d> jobs = new Queue<Point3d>();
        static readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
        static double lastT;

        public static void Say(string s)
        {
            var d = AcApp.DocumentManager.MdiActiveDocument;
            if (d != null) d.Editor.WriteMessage(s);
        }

        public static void Start()
        {
            if (running) return;
            running = true;
            swarm = new Swarm(Count);
            AcApp.DocumentManager.DocumentActivated += OnActivated;
            AcApp.DocumentManager.DocumentToBeDestroyed += OnDestroy;
            Attach(AcApp.DocumentManager.MdiActiveDocument);
            timer = new System.Windows.Forms.Timer { Interval = 33 };
            timer.Tick += OnTick;
            lastT = clock.Elapsed.TotalSeconds;
            timer.Start();
        }

        public static void Stop()
        {
            if (!running) return;
            running = false;
            timer.Stop(); timer.Tick -= OnTick; timer.Dispose(); timer = null;
            AcApp.DocumentManager.DocumentActivated -= OnActivated;
            AcApp.DocumentManager.DocumentToBeDestroyed -= OnDestroy;
            Detach();
        }

        public static void SetCount(int n)
        {
            Count = n;
            if (!running) return;
            RemoveGlyphs();
            swarm.Resize(n);
            AddGlyphs();
        }

        static void OnActivated(object s, DocumentCollectionEventArgs e)
        {
            if (e.Document == doc) return;
            Detach();
            Attach(e.Document);
        }

        static void OnDestroy(object s, DocumentCollectionEventArgs e)
        {
            if (e.Document == doc) Detach();
        }

        static void Attach(Document d)
        {
            if (d == null) return;
            doc = d;
            doc.Editor.PointMonitor += OnPointMonitor;
            doc.Database.ObjectAppended += OnAppended;
            haveCursor = false;
            foreach (var a in swarm.Agents) a.Placed = false;
            AddGlyphs();
        }

        static void Detach()
        {
            RemoveGlyphs();
            if (doc == null) return;
            try { doc.Editor.PointMonitor -= OnPointMonitor; } catch { }
            try { doc.Database.ObjectAppended -= OnAppended; } catch { }
            doc = null;
            jobs.Clear();
        }

        static void AddGlyphs()
        {
            var tm = TransientManager.CurrentTransientManager;
            foreach (var a in swarm.Agents)
            {
                var g = new Glyph(a.Color, a.Number, doc.Database);
                int order = 0;
                foreach (var ent in g.Parts) tm.AddTransient(ent, TransientDrawingMode.DirectTopmost, 128 + order++, new IntegerCollection());
                glyphs.Add(g);
            }
        }

        static void RemoveGlyphs()
        {
            var tm = TransientManager.CurrentTransientManager;
            foreach (var g in glyphs)
            {
                foreach (var ent in g.Parts) { try { tm.EraseTransient(ent, new IntegerCollection()); } catch { } }
                g.Dispose();
            }
            glyphs.Clear();
        }

        static void OnPointMonitor(object s, PointMonitorEventArgs e)
        {
            cursor = e.Context.RawPoint;   // WCS
            haveCursor = true;
        }

        static void OnAppended(object s, ObjectEventArgs e)
        {
            try
            {
                var ent = e.DBObject as Entity;
                if (ent == null || jobs.Count > 6) return;
                var ex = ent.GeometricExtents;
                jobs.Enqueue(new Point3d((ex.MinPoint.X + ex.MaxPoint.X) / 2, (ex.MinPoint.Y + ex.MaxPoint.Y) / 2, 0));
            }
            catch { }   // some objects have no extents yet
        }

        static void OnTick(object s, EventArgs e)
        {
            if (!running || doc == null || doc != AcApp.DocumentManager.MdiActiveDocument) return;
            try
            {
                double now = clock.Elapsed.TotalSeconds, dt = now - lastT; lastT = now;
                double vs = Convert.ToDouble(AcApp.GetSystemVariable("VIEWSIZE"));
                var ss = (Point2d)AcApp.GetSystemVariable("SCREENSIZE");
                double twist = Convert.ToDouble(AcApp.GetSystemVariable("VIEWTWIST"));
                double px = vs / Math.Max(1.0, ss.Y);
                double ux = Math.Cos(-twist), uy = Math.Sin(-twist);
                if (!haveCursor)
                {
                    var c = (Point3d)AcApp.GetSystemVariable("VIEWCTR");
                    cursor = c.TransformBy(doc.Editor.CurrentUserCoordinateSystem);
                }
                while (jobs.Count > 0) { var p = jobs.Dequeue(); swarm.Assign(p.X, p.Y, now); }
                swarm.Step(dt, now, cursor.X, cursor.Y, px, ux, uy);

                var tm = TransientManager.CurrentTransientManager;
                var vp = new IntegerCollection();
                double h = SizePx * px;
                for (int i = 0; i < glyphs.Count && i < swarm.Agents.Count; i++)
                {
                    var a = swarm.Agents[i];
                    glyphs[i].Place(new Point3d(a.X, a.Y, cursor.Z), h, new Vector3d(ux, uy, 0), new Vector3d(-uy, ux, 0));
                    foreach (var ent in glyphs[i].Parts) tm.UpdateTransient(ent, vp);
                }
            }
            catch (System.Exception ex)
            {
                Stop();
                Say("\nAgentCursors stopped after an error: " + ex.Message);
            }
        }
    }

    /// <summary>One cursor arrow with its numbered tag, made of plain entities that are never added to the drawing.</summary>
    sealed class Glyph : IDisposable
    {
        // unit arrow, tip at (0,0), height 1, pointing up-left like a mouse pointer
        static readonly double[][] Arrow = { new[] { 0.0, 0.0 }, new[] { 0.0, -1.0 }, new[] { 0.24, -0.78 }, new[] { 0.40, -1.12 }, new[] { 0.54, -1.06 }, new[] { 0.38, -0.72 }, new[] { 0.70, -0.70 } };
        // fill pieces (indices into Arrow); 4-point pieces are given in AutoCAD SOLID order 1-2-4-3
        static readonly int[][] Fill = { new[] { 0, 1, 2 }, new[] { 0, 2, 5 }, new[] { 0, 5, 6 }, new[] { 2, 3, 5, 4 } };

        readonly Solid[] fill = new Solid[4];
        readonly Polyline outline = new Polyline();
        readonly Solid tag = new Solid();
        readonly DBText num = new DBText();
        readonly int digits;
        public readonly List<Entity> Parts = new List<Entity>();

        public Glyph(short color, int number, Database db)
        {
            for (int i = 0; i < fill.Length; i++)
            {
                fill[i] = Fill[i].Length == 3 ? new Solid(Point3d.Origin, Point3d.Origin, Point3d.Origin) : new Solid(Point3d.Origin, Point3d.Origin, Point3d.Origin, Point3d.Origin);
                Setup(fill[i], db, color); Parts.Add(fill[i]);
            }
            for (int i = 0; i < Arrow.Length; i++) outline.AddVertexAt(i, Point2d.Origin, 0, 0, 0);
            outline.Closed = true;
            Setup(outline, db, 7); Parts.Add(outline);
            tag.SetPointAt(0, Point3d.Origin);
            Setup(tag, db, color); Parts.Add(tag);
            digits = number.ToString().Length;
            Setup(num, db, 250); num.TextString = number.ToString(); Parts.Add(num);
        }

        static void Setup(Entity e, Database db, short color)
        {
            e.SetDatabaseDefaults(db);
            e.ColorIndex = color;
            e.Layer = "0";
        }

        /// <param name="tip">arrow tip in WCS</param>
        /// <param name="h">arrow height in drawing units</param>
        /// <param name="ux">screen right</param>
        /// <param name="uy">screen up</param>
        public void Place(Point3d tip, double h, Vector3d ux, Vector3d uy)
        {
            Func<double, double, Point3d> P = (x, y) => tip + ux * (x * h) + uy * (y * h);
            for (int i = 0; i < fill.Length; i++)
                for (int k = 0; k < 4; k++)
                {   // a triangle repeats its third point as the fourth
                    int j = Fill[i][Math.Min(k, Fill[i].Length - 1)];
                    fill[i].SetPointAt((short)k, P(Arrow[j][0], Arrow[j][1]));
                }
            for (int i = 0; i < Arrow.Length; i++)
            {
                var q = P(Arrow[i][0], Arrow[i][1]);
                outline.SetPointAt(i, new Point2d(q.X, q.Y));
            }
            outline.Elevation = tip.Z;
            double w = 0.22 + 0.2 * digits, th = 0.36, x0 = 0.6, y1 = -0.95;
            tag.SetPointAt(0, P(x0, y1)); tag.SetPointAt(1, P(x0 + w, y1));
            tag.SetPointAt(2, P(x0, y1 - th)); tag.SetPointAt(3, P(x0 + w, y1 - th));
            num.Height = 0.24 * h;
            num.Rotation = Math.Atan2(ux.Y, ux.X);
            num.Position = P(x0 + 0.1, y1 - th + 0.06);
        }

        public void Dispose()
        {
            foreach (var e in Parts) e.Dispose();
        }
    }
}
