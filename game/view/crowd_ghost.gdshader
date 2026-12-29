shader_type spatial;
// Whoever covers the keeper: an outline with a light fill. crowd_ghost_depth.gdshader goes first, so no arm shows through his own chest.
render_mode unshaded, cull_back, shadows_disabled, blend_mix, depth_draw_never;
#define GHOST
#include "crowd_body.gdshaderinc"
