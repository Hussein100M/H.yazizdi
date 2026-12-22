// Moves a fake mouse over a plan and records where the arrows go, for a preview picture.
using System; using System.IO; using System.Text; using AgentCursors;
var sw = new Swarm(10); var sb = new StringBuilder("[");
double px = 0.03, t = 0, dt = 1.0 / 30;           // 0.03 m per pixel
// mouse path: (x, y, seconds to get there, pause)
double[][] path = { new[]{7110.0,3770,0,0.6}, new[]{7125.0,3776,1.2,0.8}, new[]{7128.0,3762,0.9,0.5}, new[]{7104.0,3758,1.4,1.0}, new[]{7116.0,3768,0.8,0.8} };
double cx = path[0][0], cy = path[0][1]; int frame = 0;
for (int k = 1; k < path.Length; k++)
{
    double x0 = cx, y0 = cy, x1 = path[k][0], y1 = path[k][1], T = path[k][2], P = path[k][3];
    for (double s = 0; s < T + P; s += dt, t += dt, frame++)
    {
        double u = Math.Min(1, s / T); u = u * u * (3 - 2 * u);
        cx = x0 + (x1 - x0) * u; cy = y0 + (y1 - y0) * u;
        if (frame % 9 == 0 && s > T) sw.Assign(cx + Math.Sin(frame) * 4, cy + Math.Cos(frame * 1.7) * 3, t);   // "drawing" while paused
        sw.Step(dt, t, cx, cy, px);
        sb.Append(frame == 0 ? "" : ",").Append($"{{\"c\":[{cx:F3},{cy:F3}],\"a\":[");
        for (int i = 0; i < sw.Agents.Count; i++) sb.Append(i == 0 ? "" : ",").Append($"[{sw.Agents[i].X:F3},{sw.Agents[i].Y:F3},{sw.Agents[i].Color}]");
        sb.Append("]}");
    }
}
File.WriteAllText(args[0], sb.Append("]").ToString()); Console.WriteLine($"frames {frame}");
