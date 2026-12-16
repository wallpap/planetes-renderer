#version 330
in vec3 vertex;
in vec2 part;
#joint_count
uniform mat4 lightProjection, model, bones[JOINT_COUNT];
void main() {
    gl_Position=lightProjection*model*bones[int(part.y)]*vec4(vertex,1.);
}
