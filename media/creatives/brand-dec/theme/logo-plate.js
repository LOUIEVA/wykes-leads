import {stage, C, fade, glide, span, leave} from '../../kit.js';

// Wykes brand mark: the white Wykes Contracts logo on a forest-green rounded plate with a thin green
// rule underneath. (`x`, `y`) is the plate's top-left; `anchor: 'end'` measures x from the right edge.
export const meta = {duration: 4.5, live: true};
export const defaults = {x: 1020, y: 322, width: 330, anchor: 'end', variant: 'white'};
const SRC = {white: '/library/themes/wykes/art/wykes-logo-white.png', 'two-tone': '/library/themes/wykes/art/wykes-logo-two-tone.png'};

export function mount(el, props = defaults) {
  const p = {...defaults, ...props}, st = stage(el, {mode: 'overlay'}), {root} = st;
  const w = p.width, lw = w - 56, lh = lw * 160 / 605, h = lh + 44, x = p.anchor === 'end' ? p.x - w : p.x, y = p.y;
  const g = root.append('g').attr('filter', st.lift);
  const dark = p.variant !== 'two-tone';
  g.append('rect').attr('x', x).attr('y', y).attr('width', w).attr('height', h).attr('rx', 22).attr('fill', dark ? C.forest : C.stone).attr('fill-opacity', dark ? .94 : .96);
  g.append('rect').attr('x', x + 28).attr('y', y + h - 10).attr('width', w - 56).attr('height', 4).attr('rx', 2).attr('fill', C.leaf);
  g.append('image').attr('href', SRC[p.variant] || SRC.white).attr('x', x + 28).attr('y', y + 18).attr('width', lw).attr('height', lh);
  return {seek(t) { const out = leave(t, p.life, .5); g.attr('opacity', fade(t, 0, .4) * (1 - out)).attr('transform', `translate(0 ${(1 - glide(span(t, 0, .6))) * -20})`); }};
}
