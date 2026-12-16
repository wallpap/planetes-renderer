// Camera-independent coordinates in the 1920 x 1080 title aperture.
const vec2 page = vec2(1920.,1080.);
uniform sampler2D captions;
uniform int textStyle;
uniform vec4 textBox, textMotion;
uniform vec3 textTime;

mat2 angleOfType() {
    return mat2(textMotion.x,textMotion.y,-textMotion.y,textMotion.x);
}

float penTime(vec2 q,float arrival) {
    if(textStyle==3) return arrival*(textTime.x+textTime.y);
    if(textStyle==2) return q.y>.66 ? 1.77 : .11+1.23*q.x;
    float along=textStyle==1?q.y:q.x;
    return along*textMotion.z;
}

float letterFade() {
    if(textStyle==2) return 1.43;
    if(textStyle==3) return .393;
    return min(.524,(textTime.x+textTime.y)*.205);
}

vec3 inkTone(vec2 q,float accent) {
    const vec3 ivory=vec3(1.,.981,.934);
    const vec3 dawn=vec3(1.,.849,.617);
    const vec3 ice=vec3(.764,.938,1.);
    if(textStyle==3) return mix(ice,vec3(1.,.875,.648),smoothstep(.385,.605,q.x));
    if(textStyle==2) return mix(vec3(.949,.974,1.),vec3(1.,.91,.735),accent);
    vec3 pearl=mix(ivory,vec3(.879,.977,1.),textMotion.w);
    return mix(pearl,mix(dawn,vec3(.635,1.,.928),textMotion.w),.89*accent);
}
