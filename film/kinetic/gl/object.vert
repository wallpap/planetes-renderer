#version 330
in vec3 vertex, normal;
in vec2 texcoord, part;
#joint_count
uniform mat4 projection, model, bones[JOINT_COUNT];
uniform vec3 eye;
out vec3 localView;
out vec3 position, perpendicular, local;
out vec2 st;
flat out int surface;
void main() {
    mat4 world=model*bones[int(part.y)];
    vec4 p=world*vec4(vertex,1.);
    position=p.xyz;
    localView=transpose(mat3(world))*(eye-position);
    local=vertex;
    perpendicular=mat3(world)*normal;
    st=texcoord;
    surface=int(part.x);
    gl_Position=projection*p;
}
