import L from 'leaflet';
import 'leaflet.heat';
import { useEffect, useRef } from 'react';
import { useMap } from 'react-leaflet';

interface HeatmapLayerProps {
  points: [number, number, number][];
  visible: boolean;
}

interface HeatLayerInstance extends L.Layer {
  setLatLngs: (latlngs: [number, number, number][]) => void;
}

export function HeatmapLayer({ points, visible }: HeatmapLayerProps) {
  const map = useMap();
  const layerRef = useRef<HeatLayerInstance | null>(null);

  useEffect(() => {
    if (!visible || points.length === 0) {
      if (layerRef.current) {
        map.removeLayer(layerRef.current);
        layerRef.current = null;
      }
      return;
    }

    const size = map.getSize();
    if (size.x === 0 || size.y === 0) {
      return;
    }

    const heatFactory = (L as unknown as {
      heatLayer?: (pts: [number, number, number][], opts: Record<string, unknown>) => HeatLayerInstance;
    }).heatLayer;

    if (!heatFactory) {
      return;
    }

    try {
      if (!layerRef.current) {
        layerRef.current = heatFactory(points, {
          radius: 32,
          blur: 22,
          maxZoom: 12,
          max: 1.0,
          gradient: {
            0.2: '#22c55e',
            0.4: '#eab308',
            0.6: '#f97316',
            0.8: '#ef4444',
            1.0: '#9333ea',
          },
        }).addTo(map);
      } else {
        layerRef.current.setLatLngs(points);
      }
    } catch {
      // Ignore transient canvas sizing errors during map initialization
    }
  }, [map, points, visible]);

  useEffect(() => {
    return () => {
      if (layerRef.current) {
        map.removeLayer(layerRef.current);
        layerRef.current = null;
      }
    };
  }, [map]);

  return null;
}
