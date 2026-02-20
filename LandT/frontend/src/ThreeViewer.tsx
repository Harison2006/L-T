import { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import type { Component, Mesh as ApiMesh } from './types';

type Props = {
  mesh: ApiMesh | null;
  components: Component[];
  selectedComponentId: string | null;
  onSelect: (componentId: string | null) => void;
};

function vec3ToThree(v: { x: number; y: number; z: number }) {
  return new THREE.Vector3(v.x, v.y, v.z);
}

export function ThreeViewer({ mesh, components, selectedComponentId, onSelect }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  const markerComponents = useMemo(
    () => components.filter((c) => c.display?.centroid),
    [components]
  );

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x111827);

    const camera = new THREE.PerspectiveCamera(55, 1, 0.01, 100000);
    camera.position.set(2, 2, 2);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio || 1);
    container.appendChild(renderer.domElement);

    const ambient = new THREE.AmbientLight(0xffffff, 0.7);
    scene.add(ambient);

    const dir = new THREE.DirectionalLight(0xffffff, 0.8);
    dir.position.set(5, 8, 6);
    scene.add(dir);

    const grid = new THREE.GridHelper(10, 20, 0x334155, 0x1f2937);
    scene.add(grid);

    const axes = new THREE.AxesHelper(1);
    scene.add(axes);

    // Simple orbit controls (minimal, no extra deps)
    let isDragging = false;
    let lastX = 0;
    let lastY = 0;
    let theta = Math.PI / 4;
    let phi = Math.PI / 4;
    let radius = 5;
    let target = new THREE.Vector3(0, 0, 0);

    function updateCamera() {
      const x = target.x + radius * Math.sin(phi) * Math.cos(theta);
      const y = target.y + radius * Math.cos(phi);
      const z = target.z + radius * Math.sin(phi) * Math.sin(theta);
      camera.position.set(x, y, z);
      camera.lookAt(target);
    }

    updateCamera();

    // Mesh
    let modelMesh: THREE.Mesh | null = null;
    if (mesh && mesh.positions.length > 0 && mesh.indices.length > 0) {
      const geom = new THREE.BufferGeometry();
      geom.setAttribute('position', new THREE.Float32BufferAttribute(mesh.positions, 3));
      geom.setIndex(mesh.indices);
      geom.computeVertexNormals();

      const mat = new THREE.MeshStandardMaterial({ color: 0x93c5fd, metalness: 0.1, roughness: 0.7 });
      modelMesh = new THREE.Mesh(geom, mat);
      scene.add(modelMesh);

      // Fit camera to mesh
      geom.computeBoundingBox();
      const bb = geom.boundingBox;
      if (bb) {
        const center = new THREE.Vector3();
        bb.getCenter(center);
        const size = new THREE.Vector3();
        bb.getSize(size);
        target = center;
        radius = Math.max(2, size.length());
        updateCamera();
        grid.position.set(center.x, center.y, center.z);
      }
    }

    // Component markers
    const markerGroup = new THREE.Group();
    scene.add(markerGroup);

    const markerGeometry = new THREE.SphereGeometry(0.05, 16, 16);

    const markerMeshes: THREE.Mesh[] = [];
    for (const c of markerComponents) {
      const centroid = c.display?.centroid;
      if (!centroid) continue;

      const isSelected = c.id === selectedComponentId;
      const material = new THREE.MeshStandardMaterial({
        color: isSelected ? 0xfbbf24 : 0x22c55e,
        emissive: isSelected ? 0x7c2d12 : 0x000000,
        emissiveIntensity: isSelected ? 0.4 : 0,
      });

      const m = new THREE.Mesh(markerGeometry, material);
      m.position.copy(vec3ToThree(centroid));
      m.userData = { componentId: c.id };
      markerGroup.add(m);
      markerMeshes.push(m);
    }

    // Resize
    function resize() {
      const containerEl = containerRef.current;
      if (!containerEl) return;
      const clientWidth = containerEl.clientWidth;
      const clientHeight = containerEl.clientHeight;
      renderer.setSize(clientWidth, clientHeight, false);
      camera.aspect = clientWidth / Math.max(1, clientHeight);
      camera.updateProjectionMatrix();
    }

    resize();

    const onResize = () => resize();
    window.addEventListener('resize', onResize);

    // Picking
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();

    const onPointerDown = (ev: PointerEvent) => {
      isDragging = true;
      lastX = ev.clientX;
      lastY = ev.clientY;
    };

    const onPointerUp = () => {
      isDragging = false;
    };

    const onPointerMove = (ev: PointerEvent) => {
      if (!isDragging) return;
      const dx = ev.clientX - lastX;
      const dy = ev.clientY - lastY;
      lastX = ev.clientX;
      lastY = ev.clientY;

      theta -= dx * 0.005;
      phi += dy * 0.005;
      const eps = 0.001;
      phi = Math.max(eps, Math.min(Math.PI - eps, phi));
      updateCamera();
    };

    const onWheel = (ev: WheelEvent) => {
      const delta = ev.deltaY * 0.001;
      radius = Math.max(0.2, radius * (1 + delta));
      updateCamera();
    };

    const onClick = (ev: MouseEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -(((ev.clientY - rect.top) / rect.height) * 2 - 1);

      raycaster.setFromCamera(pointer, camera);
      const hit = raycaster.intersectObjects(markerMeshes, false)[0];
      if (hit) {
        onSelect(String(hit.object.userData.componentId));
      } else {
        onSelect(null);
      }
    };

    renderer.domElement.addEventListener('pointerdown', onPointerDown);
    renderer.domElement.addEventListener('pointerup', onPointerUp);
    renderer.domElement.addEventListener('pointermove', onPointerMove);
    renderer.domElement.addEventListener('wheel', onWheel, { passive: true });
    renderer.domElement.addEventListener('click', onClick);

    let raf = 0;
    const animate = () => {
      raf = requestAnimationFrame(animate);
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('resize', onResize);

      renderer.domElement.removeEventListener('pointerdown', onPointerDown);
      renderer.domElement.removeEventListener('pointerup', onPointerUp);
      renderer.domElement.removeEventListener('pointermove', onPointerMove);
      renderer.domElement.removeEventListener('wheel', onWheel);
      renderer.domElement.removeEventListener('click', onClick);

      scene.clear();
      markerGeometry.dispose();
      if (modelMesh) {
        (modelMesh.geometry as THREE.BufferGeometry).dispose();
        (modelMesh.material as THREE.Material).dispose();
      }
      renderer.dispose();
      container.removeChild(renderer.domElement);
    };
    // We intentionally re-init the scene when mesh/components change for MVP simplicity.
  }, [mesh, markerComponents, selectedComponentId, onSelect]);

  return <div ref={containerRef} style={{ width: '100%', height: '100%' }} />;
}
