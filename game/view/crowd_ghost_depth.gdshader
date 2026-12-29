shader_type spatial;
// Draws nothing but how far away the see-through ones are.
render_mode unshaded, cull_back, shadows_disabled, blend_mix, depth_draw_always;
#define GHOST
#define DEPTH_ONLY
#include "crowd_body.gdshaderinc"
