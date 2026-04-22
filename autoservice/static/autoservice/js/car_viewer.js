let paintMeshes = [];

const container = document.getElementById('viewer');
const colorInput = document.getElementById('bodyColor');
const applyColorBtn = document.getElementById('applyColorBtn');
const currentColorHidden = document.getElementById('currentColorHidden');

if (container) {
    initViewer(container);
}

async function initViewer(container) {
    const THREE = await import('three');
    const { OrbitControls } = await import('three/addons/controls/OrbitControls.js');
    const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js');

    const modelUrl = container.dataset.modelUrl;
    const savedColor = normalizeHexColor(container.dataset.savedColor || '#ffffff');
    const paintKeyword = (container.dataset.paintKeyword || '').toLowerCase();

    if (colorInput) {
        colorInput.value = savedColor;
    }

    if (!modelUrl) {
        container.innerHTML = '<p style="color:white;padding:20px;">У этой машины не загружена 3D-модель.</p>';
        return;
    }

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x10141c);

    const camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        1000
    );
    camera.position.set(4, 2, 7);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.target.set(0, 1, 0);
    controls.update();

    const ambientLight = new THREE.AmbientLight(0xffffff, 1.4);
    scene.add(ambientLight);

    const dirLight1 = new THREE.DirectionalLight(0xffffff, 2.0);
    dirLight1.position.set(5, 10, 7);
    scene.add(dirLight1);

    const dirLight2 = new THREE.DirectionalLight(0xffffff, 1.2);
    dirLight2.position.set(-5, 6, -7);
    scene.add(dirLight2);

    const grid = new THREE.GridHelper(20, 20);
    scene.add(grid);

    const loader = new GLTFLoader();

    loader.load(
        modelUrl,
        (gltf) => {
            const model = gltf.scene;
            scene.add(model);

            const box = new THREE.Box3().setFromObject(model);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());

            model.position.x -= center.x;
            model.position.y -= center.y;
            model.position.z -= center.z;

            const maxDim = Math.max(size.x, size.y, size.z);
            if (maxDim > 0) {
                const scale = 3 / maxDim;
                model.scale.setScalar(scale);
            }

            controls.target.set(0, 0.8, 0);
            controls.update();

            paintMeshes = [];

            model.traverse((child) => {
                if (!child.isMesh) return;

                if (Array.isArray(child.material)) {
                    child.material = child.material.map((m) => m.clone());
                } else if (child.material) {
                    child.material = child.material.clone();
                }

                const meshName = (child.name || '').toLowerCase();

                const materialName = Array.isArray(child.material)
                    ? child.material.map(m => (m?.name || '').toLowerCase()).join(' ')
                    : ((child.material?.name || '').toLowerCase());

                console.log('Mesh:', child.name, 'Material:', materialName);

                const matchByKeyword =
                    paintKeyword &&
                    (meshName.includes(paintKeyword) || materialName.includes(paintKeyword));

                const fallbackMatch =
                    meshName.includes('paint') ||
                    materialName.includes('paint') ||
                    meshName.includes('body') ||
                    materialName.includes('body') ||
                    meshName.includes('carbody') ||
                    materialName.includes('carbody');

                if (matchByKeyword || fallbackMatch) {
                    paintMeshes.push(child);
                }
            });

            console.log('Найдены элементы кузова:', paintMeshes);

            applyBodyColor(savedColor);
        },
        undefined,
        (error) => {
            console.error('Ошибка загрузки модели:', error);
            container.innerHTML = '<p style="color:white;padding:20px;">Не удалось загрузить 3D-модель.</p>';
        }
    );

    if (applyColorBtn) {
        applyColorBtn.addEventListener('click', () => {
            const color = normalizeHexColor(colorInput?.value || '#ffffff');
            applyBodyColor(color);

            if (currentColorHidden) {
                currentColorHidden.value = color;
            }
        });
    }

    if (colorInput) {
        colorInput.addEventListener('input', () => {
            const color = normalizeHexColor(colorInput.value);

            if (currentColorHidden) {
                currentColorHidden.value = color;
            }
        });
    }

    function applyBodyColor(color) {
        if (!paintMeshes.length) {
            console.warn('Не найден материал кузова. Проверь paint_keyword у модели.');
            return;
        }

        paintMeshes.forEach((mesh) => {
            const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];

            materials.forEach((material) => {
                if (!material || !material.color) return;

                material.color.set(color);
                material.needsUpdate = true;
            });
        });
    }

    function animate() {
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }

    animate();

    window.addEventListener('resize', () => {
        const width = container.clientWidth;
        const height = container.clientHeight;

        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
    });
}

function normalizeHexColor(value) {
    if (typeof value !== 'string') return '#ffffff';
    const color = value.trim();

    if (/^#[0-9A-Fa-f]{6}$/.test(color)) {
        return color;
    }

    return '#ffffff';
}

