// Motion of the agent arrows. Plain C#, no AutoCAD types, so it can be tested anywhere.
// Positions are in drawing units; sizes are given in screen pixels and turned into
// drawing units with "px" (drawing units per pixel) on every step.
using System;
using System.Collections.Generic;

namespace AgentCursors
{
    public sealed class Agent
    {
        public int Number;          // shown on the tag, 1..n
        public short Color;         // AutoCAD colour index
        public double X, Y;         // arrow tip
        public double SlotAngle;    // where it hangs around the mouse
        public double SlotRadius;   // pixels
        public double Rate;         // how fast it catches up (1/s)
        public double Phase;        // for the small wobble
        public bool HasJob;         // flying to a newly drawn element
        public double JobX, JobY, JobUntil;
        public bool Placed;
    }

    public sealed class Swarm
    {
        public static readonly short[] Palette = { 1, 30, 2, 92, 3, 4, 140, 150, 6, 210, 40, 130, 11, 52, 172, 230, 62, 112, 20, 190, 50, 100, 160, 240 };
        public readonly List<Agent> Agents = new List<Agent>();
        /// <summary>Where the lead arrow sits relative to the mouse, in pixels along screen right / screen "up" axis.</summary>
        public double LeadDx = 14, LeadDy = -10;
        readonly Random rnd;
        double nextShuffle;
        int nextJob;
        double lastCx, lastCy, speed;   // speed of the mouse, pixels per second

        public Swarm(int count, int seed = 7)
        {
            rnd = new Random(seed);
            Resize(count);
        }

        public void Resize(int count)
        {
            count = Math.Max(1, Math.Min(count, Palette.Length));
            while (Agents.Count > count) Agents.RemoveAt(Agents.Count - 1);
            while (Agents.Count < count)
            {
                int i = Agents.Count;
                Agents.Add(new Agent
                {
                    Number = i + 1,
                    Color = Palette[i % Palette.Length],
                    SlotAngle = rnd.NextDouble() * Math.PI * 2,
                    SlotRadius = i == 0 ? 0 : 45 + rnd.NextDouble() * 150,
                    Rate = i == 0 ? 18 : 2.2 + rnd.NextDouble() * 4.5,
                    Phase = rnd.NextDouble() * 10,
                });
            }
        }

        /// <summary>Send a free agent to a spot where something was just drawn.</summary>
        public void Assign(double x, double y, double now)
        {
            if (Agents.Count < 2) return;
            for (int k = 0; k < Agents.Count - 1; k++)
            {
                nextJob = nextJob % (Agents.Count - 1) + 1;   // never the lead (agent 1)
                var a = Agents[nextJob];
                if (a.HasJob && k < Agents.Count - 2) continue;
                a.HasJob = true; a.JobX = x; a.JobY = y; a.JobUntil = now + 1.1;
                return;
            }
        }

        /// <param name="dt">seconds since the last step</param>
        /// <param name="cx">mouse point x (drawing units)</param>
        /// <param name="cy">mouse point y</param>
        /// <param name="px">drawing units per screen pixel</param>
        /// <param name="ux">screen "right" direction x (in drawing units, length 1)</param>
        /// <param name="uy">screen "right" direction y</param>
        public void Step(double dt, double now, double cx, double cy, double px, double ux = 1, double uy = 0)
        {
            dt = Math.Max(0.001, Math.Min(dt, 0.1));
            double vx = -uy, vy = ux;                    // screen "up"
            double d = Math.Sqrt((cx - lastCx) * (cx - lastCx) + (cy - lastCy) * (cy - lastCy)) / px;
            speed = speed * 0.8 + 0.2 * (d / dt);
            lastCx = cx; lastCy = cy;

            if (now > nextShuffle && Agents.Count > 1)   // someone moves to a new spot now and then
            {
                var a = Agents[1 + rnd.Next(Agents.Count - 1)];
                a.SlotAngle = rnd.NextDouble() * Math.PI * 2;
                a.SlotRadius = 45 + rnd.NextDouble() * 150;
                nextShuffle = now + 0.6 + rnd.NextDouble() * 1.4;
            }

            foreach (var a in Agents)
            {
                double tx, ty, rate = a.Rate;
                if (a.Number == 1)
                {   // the lead sits just beside the real cursor
                    tx = cx + (LeadDx * ux + LeadDy * vx) * px; ty = cy + (LeadDx * uy + LeadDy * vy) * px;
                }
                else if (a.HasJob)
                {
                    tx = a.JobX; ty = a.JobY; rate = Math.Max(rate, 7);
                    if (now > a.JobUntil) a.HasJob = false;
                }
                else
                {
                    // spread wider while the mouse is still, gather in while it moves fast
                    double spread = 1.0 / (1.0 + speed / 900.0);
                    double r = a.SlotRadius * (0.45 + 0.75 * spread);
                    double wob = 10 * Math.Sin(now * 1.7 + a.Phase), wob2 = 8 * Math.Cos(now * 1.3 + 2 * a.Phase);
                    double sx = Math.Cos(a.SlotAngle) * r + wob, sy = Math.Sin(a.SlotAngle) * r + wob2;
                    tx = cx + (sx * ux + sy * vx) * px; ty = cy + (sx * uy + sy * vy) * px;
                }
                if (!a.Placed) { a.X = tx; a.Y = ty; a.Placed = true; continue; }
                double f = 1 - Math.Exp(-dt * rate);
                a.X += (tx - a.X) * f; a.Y += (ty - a.Y) * f;
            }
        }
    }
}
