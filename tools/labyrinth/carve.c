// Digs a Neverdeep floor the way Hearth Engine does (hearth-game terrain_cuts.rs: the same cuts, in the same order, with
// the same noise), column by column, and finds every floor you can stand on. Used by check_floor.py, which compiles it.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t kind; float a[3], b[3], r, q; } Cut;   // kinds as in check_floor.py
enum { DIG, TUNNEL, DIGBOX, FILLBOX, CAVE, RIFT, BOULDER };

static inline float h3(int32_t x, int32_t y, int32_t z) {
    uint32_t k = ((uint32_t)x * 0x8DA6B343u) ^ ((uint32_t)y * 0xD8163841u) ^ ((uint32_t)z * 0xCB1AB31Fu);
    k ^= k >> 13; k *= 0x5BD1E995u; k ^= k >> 15;
    return (k & 0xFFFF) / 32767.5f - 1.0f;
}
static inline float mix(float a, float b, float t) { return a + (b - a) * t; }
static float noise3(float px, float py, float pz) {
    float ix = floorf(px), iy = floorf(py), iz = floorf(pz), fx = px - ix, fy = py - iy, fz = pz - iz;
    float ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy), uz = fz * fz * (3 - 2 * fz);
    int32_t x = (int32_t)ix, y = (int32_t)iy, z = (int32_t)iz;
    float a = mix(h3(x, y, z), h3(x + 1, y, z), ux), b = mix(h3(x, y + 1, z), h3(x + 1, y + 1, z), ux);
    float c = mix(h3(x, y, z + 1), h3(x + 1, y, z + 1), ux), d = mix(h3(x, y + 1, z + 1), h3(x + 1, y + 1, z + 1), ux);
    return mix(mix(a, b, uy), mix(c, d, uy), uz);
}
static float rough_noise(float x, float y, float z) {
    return noise3(x, y, z) * 0.6f + noise3(x * 2.03f + 17, y * 2.03f + 17, z * 2.03f + 17) * 0.3f + noise3(x * 4.1f + 41, y * 4.1f + 41, z * 4.1f + 41) * 0.15f;
}
static float boxd(const float *p, const float *lo, const float *hi) {
    float m = -1e9f, s = 0;
    for (int i = 0; i < 3; i++) {
        float q = fabsf(p[i] - (lo[i] + hi[i]) * 0.5f) - (hi[i] - lo[i]) * 0.5f;
        if (q > m) m = q;
        if (q > 0) s += q * q;
    }
    return sqrtf(s) + (m < 0 ? m : 0);
}
static void reach(const Cut *c, float *lo, float *hi) {
    for (int i = 0; i < 3; i++) {
        float r = 0, a = c->a[i], b = c->a[i];
        switch (c->kind) {
            case DIG: r = c->r; break;
            case CAVE: case BOULDER: r = c->r * (1 + c->q); break;
            case TUNNEL: b = c->b[i]; r = c->r; break;
            case RIFT: b = c->b[i]; r = c->q; break;
            default: b = c->b[i];
        }
        lo[i] = fminf(a, b) - r; hi[i] = fmaxf(a, b) + r;
    }
}
static inline float apply(const Cut *c, float f, const float *p) {
    switch (c->kind) {
        case TUNNEL: {
            float ab[3], d = 0, l = 0;
            for (int i = 0; i < 3; i++) { ab[i] = c->b[i] - c->a[i]; d += (p[i] - c->a[i]) * ab[i]; l += ab[i] * ab[i]; }
            float t = l > 0 ? fminf(1, fmaxf(0, d / l)) : 0, s = 0, oz = c->a[2] + ab[2] * t;
            for (int i = 0; i < 3; i++) { float e = p[i] - (c->a[i] + ab[i] * t); s += e * e; }
            return fmaxf(f, fminf(c->r - sqrtf(s), p[2] - (oz - c->q)));
        }
        case DIGBOX: return fmaxf(f, -boxd(p, c->a, c->b));
        case FILLBOX: return fminf(f, boxd(p, c->a, c->b));
        case RIFT: {
            float d = boxd(p, c->a, c->b);
            if (d > c->q + 1) return f;
            if (fabsf(d) > c->q * 1.06f + 1) return fmaxf(f, -d);
            return fmaxf(f, -(d - c->q * rough_noise(p[0] / 2.5f, p[1] / 2.5f, p[2] / 2.5f)));
        }
        default: {
            float e[3], d = 0;
            for (int i = 0; i < 3; i++) { e[i] = p[i] - c->a[i]; d += e[i] * e[i]; }
            d = sqrtf(d);
            if (c->kind == DIG) return fmaxf(f, c->r - d);
            if (d > c->r * (1 + c->q) + 1) return f;
            float s = c->kind == CAVE ? fmaxf(c->r * 0.2f, 0.5f) : fmaxf(c->r * 0.45f, 0.3f), k = c->kind == CAVE ? 0.013f : 0.07f, n = 0;
            if (d > c->r * (1 - 1.06f * c->q) - 1)
                n = rough_noise(e[0] / s + c->a[0] * k, e[1] / s + c->a[1] * k, e[2] / s + c->a[2] * k);
            float edge = c->r * (1 + c->q * n) - d;
            return c->kind == CAVE ? fmaxf(f, edge) : fminf(f, -edge);
        }
    }
}

// Air spans of every column: col[k] = first span of column k (nx * ny + 1 long); lo/hi/up = each span's floor, roof and whether
// it runs to the top of the grid. Returns the number of spans (or -1 when they don't fit in cap).
long carve(const Cut *cuts, long n, float x0, float y0, float z0, long nx, long ny, long nz, float cell, int64_t *col, float *lo, float *hi, long cap) {
    enum { T = 40 };
    long tx = (nx + T - 1) / T, count = 0;
    int64_t *cn = calloc(nx * ny + 1, sizeof *cn);
    float *f = malloc(sizeof(float) * T * T * nz);
    float *rl = malloc(sizeof(float) * n * 6);
    for (long i = 0; i < n; i++) reach(&cuts[i], rl + i * 6, rl + i * 6 + 3);
    long *list = malloc(sizeof(long) * n);
    for (long ty = 0; ty * T < ny; ty++) {
        // the row of columns is written in order, so spans go through a per-row buffer
        long h = ny - ty * T < T ? ny - ty * T : T, room = 1 << 16;
        float **buf = calloc(h, sizeof *buf); long *len = calloc(h, sizeof *len), *mx = calloc(h, sizeof *mx);
        for (long y = 0; y < h; y++) { mx[y] = room; buf[y] = malloc(sizeof(float) * 2 * room); }
        for (long t = 0; t < tx; t++) {
            long w = nx - t * T < T ? nx - t * T : T, m = 0;
            float bx = x0 + t * T * cell, by = y0 + ty * T * cell, ex = bx + w * cell, ey = by + h * cell;
            for (long i = 0; i < n; i++) if (rl[i * 6] - cell < ex && rl[i * 6 + 3] + cell > bx && rl[i * 6 + 1] - cell < ey && rl[i * 6 + 4] + cell > by) list[m++] = i;
            if (!m) continue;
            for (long y = 0; y < h; y++) for (long x = 0; x < w; x++) for (long z = 0; z < nz; z++) f[(y * T + x) * nz + z] = z0 + z * cell;
            for (long j = 0; j < m; j++) {
                const Cut *c = &cuts[list[j]]; const float *q = rl + list[j] * 6;
                long a[3], b[3]; float o[3] = { bx, by, z0 }; long lim[3] = { w, h, nz };
                for (int i = 0; i < 3; i++) {
                    a[i] = (long)floorf((q[i] - o[i]) / cell) - 1; b[i] = (long)ceilf((q[i + 3] - o[i]) / cell) + 1;
                    if (a[i] < 0) a[i] = 0;
                    if (b[i] > lim[i] - 1) b[i] = lim[i] - 1;
                }
                for (long y = a[1]; y <= b[1]; y++) for (long x = a[0]; x <= b[0]; x++) {
                    float *g = f + (y * T + x) * nz;
                    for (long z = a[2]; z <= b[2]; z++) { float p[3] = { bx + x * cell, by + y * cell, z0 + z * cell }; g[z] = apply(c, g[z], p); }
                }
            }
            for (long y = 0; y < h; y++) for (long x = 0; x < w; x++) {
                float *g = f + (y * T + x) * nz; long c = (ty * T + y) * nx + t * T + x, z = 0;
                while (z < nz) {
                    if (g[z] <= 0) { z++; continue; }
                    long s = z;
                    while (z < nz && g[z] > 0) z++;
                    float a = s ? z0 + (s - 1 + -g[s - 1] / (g[s] - g[s - 1])) * cell : z0;
                    float b = z < nz ? z0 + (z - 1 + g[z - 1] / (g[z - 1] - g[z])) * cell : 1e6f;
                    if (len[y] == mx[y]) { mx[y] *= 2; buf[y] = realloc(buf[y], sizeof(float) * 2 * mx[y]); }
                    buf[y][len[y] * 2] = a; buf[y][len[y]++ * 2 + 1] = b; cn[c]++;
                }
            }
        }
        for (long y = 0; y < h; y++) {
            if (count + len[y] > cap) return -1;
            for (long i = 0; i < len[y]; i++) { lo[count] = buf[y][i * 2]; hi[count++] = buf[y][i * 2 + 1]; }
            free(buf[y]);
        }
        free(buf); free(len); free(mx);
    }
    int64_t s = 0;
    for (long c = 0; c <= nx * ny; c++) { col[c] = s; if (c < nx * ny) s += cn[c]; }
    free(cn); free(f); free(rl); free(list);
    return count;
}

// Which spans you can step between: link[s*4 + d] is the span you walk on to (east, north, west, south), or -1. `ok` marks the
// spans you can stand in.
void links(long nx, long ny, const int64_t *col, const float *lo, const float *hi, const uint8_t *ok, float step, float head, int64_t *link) {
    const long dx[4] = { 1, 0, -1, 0 }, dy[4] = { 0, 1, 0, -1 };
    for (long y = 0; y < ny; y++) for (long x = 0; x < nx; x++) for (int64_t s = col[y * nx + x]; s < col[y * nx + x + 1]; s++) for (int d = 0; d < 4; d++) {
        link[s * 4 + d] = -1;
        long u = x + dx[d], v = y + dy[d];
        if (!ok[s] || u < 0 || v < 0 || u >= nx || v >= ny) continue;
        for (int64_t t = col[v * nx + u]; t < col[v * nx + u + 1]; t++)
            if (ok[t] && fabsf(lo[t] - lo[s]) <= step && fminf(hi[t], hi[s]) - fmaxf(lo[t], lo[s]) >= head) { link[s * 4 + d] = t; break; }
    }
}

// The shortest walk (metres) from `start` to every span, over the links and the extra ways (bridges, ladders): 1e30 where
// there's none.
typedef struct { float d; int64_t s; } Item;
static void push(Item **h, long *n, long *cap, Item it) {
    if (*n == *cap) { *cap *= 2; *h = realloc(*h, sizeof(Item) * *cap); }
    long i = (*n)++;
    while (i && (*h)[(i - 1) / 2].d > it.d) { (*h)[i] = (*h)[(i - 1) / 2]; i = (i - 1) / 2; }
    (*h)[i] = it;
}
static Item pop(Item *h, long *n) {
    Item top = h[0], it = h[--*n];
    long i = 0;
    for (;;) {
        long c = i * 2 + 1;
        if (c >= *n) break;
        if (c + 1 < *n && h[c + 1].d < h[c].d) c++;
        if (h[c].d >= it.d) break;
        h[i] = h[c]; i = c;
    }
    h[i] = it;
    return top;
}
void walk(long n, const int64_t *link, const float *lo, float cell, int64_t start, long ne, const int64_t *ea, const int64_t *eb, const float *ew, float *dist) {
    for (long i = 0; i < n; i++) dist[i] = 1e30f;
    int64_t *first = malloc(sizeof(int64_t) * n), *next = malloc(sizeof(int64_t) * (ne * 2 + 1));
    for (long i = 0; i < n; i++) first[i] = -1;
    for (long e = 0; e < ne * 2; e++) { int64_t a = e & 1 ? eb[e / 2] : ea[e / 2]; next[e] = first[a]; first[a] = e; }
    long hn = 0, cap = 1 << 16; Item *h = malloc(sizeof(Item) * cap);
    dist[start] = 0; push(&h, &hn, &cap, (Item){ 0, start });
    while (hn) {
        Item it = pop(h, &hn);
        if (it.d > dist[it.s]) continue;
        for (int d = 0; d < 8; d++) {
            int64_t t;
            if (d < 4) t = link[it.s * 4 + d];
            else {   // corner to corner, only when both ways round the corner are open
                int64_t a = link[it.s * 4 + d - 4], b = link[it.s * 4 + (d - 3) % 4];
                if (a < 0 || b < 0) continue;
                t = link[a * 4 + (d - 3) % 4];
                if (t < 0 || link[b * 4 + d - 4] != t) continue;
            }
            if (t < 0) continue;
            float flat = d < 4 ? cell : cell * 1.41421f, dz = lo[t] - lo[it.s], nd = it.d + sqrtf(flat * flat + dz * dz);
            if (nd < dist[t]) { dist[t] = nd; push(&h, &hn, &cap, (Item){ nd, t }); }
        }
        for (int64_t e = first[it.s]; e >= 0; e = next[e]) {
            int64_t t = e & 1 ? ea[e / 2] : eb[e / 2]; float nd = it.d + ew[e / 2];
            if (nd < dist[t]) { dist[t] = nd; push(&h, &hn, &cap, (Item){ nd, t }); }
        }
    }
    free(h); free(first); free(next);
}
