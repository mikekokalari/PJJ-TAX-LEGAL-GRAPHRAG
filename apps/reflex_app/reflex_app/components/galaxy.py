"""Galaxy background component using WebGL shader - Jupiter warm colors."""

import reflex as rx

GALAXY_CANVAS_HTML = '''
<canvas id="galaxy-canvas"></canvas>
'''

GALAXY_SHADER_SCRIPT = '''
(function() {
    // Wait for DOM to be ready
    function initGalaxy() {
        const canvas = document.getElementById('galaxy-canvas');
        if (!canvas) {
            // Retry if canvas not found yet
            setTimeout(initGalaxy, 100);
            return;
        }

    const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
    if (!gl) {
        console.warn('WebGL not supported, falling back to CSS stars');
        return;
    }

    // Vertex shader
    const vertexShaderSource = `
        attribute vec2 a_position;
        void main() {
            gl_Position = vec4(a_position, 0.0, 1.0);
        }
    `;

    // Fragment shader - animated starfield with Jupiter warm colors
    const fragmentShaderSource = `
        precision highp float;

        uniform vec2 u_resolution;
        uniform float u_time;

        // Grey/neutral color palette
        const vec3 GOLD = vec3(0.61, 0.64, 0.69);      // #9CA3AF
        const vec3 ORANGE = vec3(0.42, 0.42, 0.42);    // #6B6B6B
        const vec3 AMBER = vec3(0.76, 0.76, 0.76);     // #C2C2C2
        const vec3 DEEP_ORANGE = vec3(0.29, 0.29, 0.29);  // #4A4A4A

        // Hash function for pseudo-random
        float hash(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
        }

        // 2D noise
        float noise(vec2 p) {
            vec2 i = floor(p);
            vec2 f = fract(p);
            f = f * f * (3.0 - 2.0 * f);

            float a = hash(i);
            float b = hash(i + vec2(1.0, 0.0));
            float c = hash(i + vec2(0.0, 1.0));
            float d = hash(i + vec2(1.0, 1.0));

            return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
        }

        // Star layer with glow
        float stars(vec2 uv, float density, float size, float time) {
            vec2 gv = fract(uv * density) - 0.5;
            vec2 id = floor(uv * density);

            float star = 0.0;

            // Check neighboring cells for smoother look
            for(int y = -1; y <= 1; y++) {
                for(int x = -1; x <= 1; x++) {
                    vec2 offset = vec2(float(x), float(y));
                    vec2 cellId = id + offset;

                    float n = hash(cellId);
                    if(n > 0.85) {  // Star probability
                        vec2 starPos = vec2(hash(cellId + 100.0), hash(cellId + 200.0)) - 0.5;
                        vec2 diff = gv - offset - starPos;
                        float d = length(diff);

                        // Twinkle effect
                        float twinkle = sin(time * (1.0 + n * 3.0) + n * 6.28) * 0.5 + 0.5;
                        twinkle = mix(0.4, 1.0, twinkle);

                        // Star with glow
                        float brightness = n * twinkle;
                        float starSize = size * (0.5 + n * 0.5);
                        star += (starSize / (d * d + 0.001)) * brightness * 0.015;
                    }
                }
            }

            return star;
        }

        // Nebula cloud effect
        float nebula(vec2 uv, float time) {
            float n = 0.0;
            float amp = 0.5;
            vec2 p = uv;

            for(int i = 0; i < 4; i++) {
                n += noise(p + time * 0.02) * amp;
                p *= 2.0;
                amp *= 0.5;
            }

            return n * 0.15;  // Subtle nebula
        }

        void main() {
            vec2 uv = gl_FragCoord.xy / u_resolution.xy;
            vec2 centered = (gl_FragCoord.xy - 0.5 * u_resolution.xy) / min(u_resolution.x, u_resolution.y);

            // Slow rotation
            float angle = u_time * 0.02;
            mat2 rot = mat2(cos(angle), -sin(angle), sin(angle), cos(angle));
            vec2 rotatedUv = rot * centered;

            // Multiple star layers at different depths - REDUCED for subtlety
            float layer1 = stars(rotatedUv + vec2(0.0, u_time * 0.005), 25.0, 0.8, u_time);
            float layer2 = stars(rotatedUv * 1.5 + vec2(u_time * 0.003, 0.0), 40.0, 0.5, u_time * 1.3);
            float layer3 = stars(rotatedUv * 2.0 + vec2(0.0, -u_time * 0.002), 60.0, 0.3, u_time * 0.7);

            // Combine layers with different colors - REDUCED INTENSITY
            vec3 color = vec3(0.0);
            color += GOLD * layer1 * 0.35;
            color += ORANGE * layer2 * 0.3;
            color += AMBER * layer3 * 0.2;

            // Add subtle nebula glow - reduced
            float neb = nebula(rotatedUv * 3.0, u_time);
            color += DEEP_ORANGE * neb * 0.1;

            // Vignette effect (darker edges) - stronger vignette for focus
            float vignette = 1.0 - length(centered) * 0.6;
            vignette = clamp(vignette, 0.0, 1.0);
            color *= vignette;

            // Very subtle ambient glow
            color += ORANGE * 0.008;

            gl_FragColor = vec4(color, 1.0);
        }
    `;

    // Compile shader
    function compileShader(gl, source, type) {
        const shader = gl.createShader(type);
        gl.shaderSource(shader, source);
        gl.compileShader(shader);

        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
            console.error('Shader compile error:', gl.getShaderInfoLog(shader));
            gl.deleteShader(shader);
            return null;
        }
        return shader;
    }

    // Create program
    const vertexShader = compileShader(gl, vertexShaderSource, gl.VERTEX_SHADER);
    const fragmentShader = compileShader(gl, fragmentShaderSource, gl.FRAGMENT_SHADER);

    if (!vertexShader || !fragmentShader) return;

    const program = gl.createProgram();
    gl.attachShader(program, vertexShader);
    gl.attachShader(program, fragmentShader);
    gl.linkProgram(program);

    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        console.error('Program link error:', gl.getProgramInfoLog(program));
        return;
    }

    gl.useProgram(program);

    // Full-screen quad
    const positions = new Float32Array([
        -1, -1,
         1, -1,
        -1,  1,
        -1,  1,
         1, -1,
         1,  1,
    ]);

    const positionBuffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
    gl.bufferData(gl.ARRAY_BUFFER, positions, gl.STATIC_DRAW);

    const positionLocation = gl.getAttribLocation(program, 'a_position');
    gl.enableVertexAttribArray(positionLocation);
    gl.vertexAttribPointer(positionLocation, 2, gl.FLOAT, false, 0, 0);

    // Uniforms
    const resolutionLocation = gl.getUniformLocation(program, 'u_resolution');
    const timeLocation = gl.getUniformLocation(program, 'u_time');

    // Resize handler
    function resize() {
        const dpr = Math.min(window.devicePixelRatio, 2);
        canvas.width = window.innerWidth * dpr;
        canvas.height = window.innerHeight * dpr;
        gl.viewport(0, 0, canvas.width, canvas.height);
    }

    resize();
    window.addEventListener('resize', resize);

    // Animation loop
    let startTime = Date.now();
    let animationId;

    function render() {
        const time = (Date.now() - startTime) * 0.001;

        gl.uniform2f(resolutionLocation, canvas.width, canvas.height);
        gl.uniform1f(timeLocation, time);

        gl.drawArrays(gl.TRIANGLES, 0, 6);

        animationId = requestAnimationFrame(render);
    }

    render();

    // Cleanup on page navigation
    window.addEventListener('beforeunload', () => {
        cancelAnimationFrame(animationId);
    });
    }

    // Start initialization
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initGalaxy);
    } else {
        initGalaxy();
    }
})();
'''


def galaxy_background() -> rx.Component:
    """Full-screen animated galaxy/starfield background with Jupiter warm colors.

    Creates a WebGL-based animated starfield with:
    - Multiple star layers at different depths
    - Warm Jupiter color palette (gold, orange, amber)
    - Slow rotation and twinkling effects
    - Subtle nebula glow
    """
    return rx.fragment(
        rx.html(GALAXY_CANVAS_HTML),
        rx.script(GALAXY_SHADER_SCRIPT),
    )
