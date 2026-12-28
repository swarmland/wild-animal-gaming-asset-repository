shader_type spatial;
render_mode unshaded, cull_disabled, world_vertex_coords, shadows_disabled;
uniform vec2 ground_offset;
uniform float foot_height;
varying float clearance;

void vertex(){
    clearance=max(VERTEX.y,0.);
    VERTEX.xz+=VERTEX.y*ground_offset;
    VERTEX.y=0.;
    // Move only along the view ray to preserve the projected footprint.
    vec3 ray=-INV_VIEW_MATRIX[2].xyz;
    if(PROJECTION_MATRIX[3][3]==0.) ray=normalize(VERTEX-INV_VIEW_MATRIX[3].xyz);
    VERTEX+=ray*clearance*.12;
}
void fragment(){
    float contact=1.-smoothstep(.1*foot_height,2.5*foot_height,clearance);
    ALBEDO=vec3(contact);
}
