import {stage, look, C, up, fit, capH, txt, glyphs, settle, fade, glide, span, leave} from '../../kit.js';

// Wykes contact bar: a forest-green card with a Wykes-green edge, caps lead-in in stone,
// the number in heavy white type and "on WhatsApp" in the serif italic. (`y`) is the card's top.
export const meta = {duration: 4.5, live: true};
export const defaults = {label: 'For quotations contact', number: '{me.handle}', y: 1330, accent: 'leaf'};

export function mount(el, props = defaults) {
  const st = stage(el, {mode: 'overlay'}), {root} = st, x = 60, w = 960, h = 190, y = props.y;
  const lsize = fit(up(props.label), w - 300, 30, {role: 'label'}), nsize = fit(props.number, w - 330, 96, {role: 'head'});
  const card = root.append('g').attr('filter', st.lift), g = card.append('g');
  g.append('rect').attr('x', x).attr('y', y).attr('width', w).attr('height', h).attr('rx', 34).attr('fill', C.forest);
  g.append('rect').attr('x', x).attr('y', y).attr('width', 22).attr('height', h).attr('rx', 11).attr('fill', C.leaf);
  const dot = g.append('circle').attr('cx', x + 84).attr('cy', y + h / 2).attr('r', 26).attr('fill', C.leaf);
  const lab = txt(g, x + 140, y + 56, up(props.label), {size: lsize, role: 'label', color: C.sky});
  const lab2 = txt(g, x + w - 40, y + 56, 'on WhatsApp', {size: 34, role: 'serif', color: C.leaf, anchor: 'end'});
  const num = glyphs(g, props.number, x + 140, y + 80 + capH(nsize, {role: 'head'}), nsize, {color: C.white, role: 'head'});
  return {
    seek(t) {
      const out = leave(t, props.life, .5), e = glide(span(t, 0, .7));
      card.attr('opacity', fade(t, 0, .35) * (1 - out)).attr('transform', `translate(0 ${(1 - e) * 60 + out * 40})`);
      dot.attr('r', 26 * glide(span(t, .2, .5)));
      lab.attr('opacity', fade(t, .3, .5)); lab2.attr('opacity', fade(t, .5, .5));
      settle(num, span(t, .35, .9), out, .35);
    },
  };
}
