#include "heavens.glsl"
uniform sampler2D dome;
uniform vec4 space;
uniform vec3 solar;

vec3 horizon(vec3 d, float lod, bool disk) {
    float angle=.5+atan(d.x,-d.z)/TAU;
    float altitude=asin(clamp(d.y,.0,1.))*(2./PI);
    vec4 air=textureLod(dome,vec2(angle,altitude),lod);
    float transmission=air.a;
    vec3 result=air.rgb;
    float distanceToLight=length(d-sun);
    if(disk) {
        float radius=.01473;
        float aa=.859/(focal*resolution.y);
        float solarDisc=invstep(radius-aa,radius+aa,distanceToLight);
        float corona=.811*glow(distanceToLight/.038)+.167*glow(distanceToLight/.081);
        result+=solar*transmission*(19.*solarDisc+corona);
        if(space.x>.17 && d.y>.0) {
            vec3 axis=normalize(vec3(sin(space.y),space.z,-cos(space.y)));
            float r=space.w;
            float dMoon=length(cross(d,axis));
            float cover=invstep(r-aa,r+aa,dMoon)*step(0.,dot(d,axis));
            float clearSky=smoothstep(.002,.187,d.y);
            vec3 starlight=night(d,-1.57+.000617*t,.837);
            result+=space.x*transmission*starlight*(1.-cover)*clearSky;
            if(cover>.0) {
                vec3 source=normalize(.42*sun+.779*vec3(.71,.73,.014));
                vec3 moon=luna(d,axis,r,source);
                float opacity=cover*min(1.,transmission*1.73)*sat(.416+.51*space.x);
                result=mix(result,moon+result*(.867-.483*clearSky),opacity);
            }
        }
    }
    return result;
}
