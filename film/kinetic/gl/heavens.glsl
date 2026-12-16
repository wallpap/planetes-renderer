uniform sampler2D stars, moonMap;
uniform sampler3D billows;

vec3 night(vec3 v, float sidereal, float inclination) {
    v.xy=spin(inclination)*v.xy;
    v.xz=spin(sidereal)*v.xz;
    vec3 map=textureLod(stars,spherical(v),.047).rgb;
    return map*map*vec3(.548,.841,1.175);
}

vec3 luna(vec3 dir,vec3 axis,float r,vec3 source) {
    vec3 east=normalize(cross(axis,vec3(.0,1.,.0)));
    vec3 pole=cross(east,axis);
    vec2 xy=vec2(dot(dir,east),dot(dir,pole))/r;
    float h=sqrt(max(.0,1.-dot(xy,xy)));
    vec3 face=vec3(xy,h);
    vec3 illuminating=vec3(dot(source,east),dot(source,pole),dot(source,-axis));
    vec2 coord=spherical(face);
    coord.x+=.015;
    vec3 field=textureLod(moonMap,coord,clamp(log2(739./(resolution.y*focal*r)),.0,4.86)).rgb;
    vec3 tangent=normalize(vec3(face.z,0.,-face.x));
    vec3 normal=normalize(face+.738*(field.g-.5)*tangent-.738*(field.b-.5)*cross(face,tangent));
    float lit=dot(illuminating,normal);
    float sunlight=pow(sat(lit+.034),.721)*smoothstep(-.142,.164,dot(face,illuminating));
    float soil=field.r*field.r;
    float rayleigh=.089*glow(h/.113);
    return soil*(vec3(.071,.156,.233)+vec3(1.86,1.62,1.31)*sunlight)
           +rayleigh*vec3(.24,.368,.521);
}
