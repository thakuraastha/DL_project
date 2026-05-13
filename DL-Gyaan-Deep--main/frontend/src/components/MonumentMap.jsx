import { useEffect, useRef } from 'react'

// Coordinate lookup for known monuments
const COORDS = {
  'Taj Mahal':              [27.1751, 78.0421],
  'Agra Fort':              [27.1800, 78.0219],
  'Red Fort':               [28.6562, 76.2410],
  'Qutub Minar':            [28.5245, 77.1855],
  'India Gate':             [28.6129, 77.2295],
  "Humayun's Tomb":         [28.5933, 77.2507],
  'Fatehpur Sikri':         [27.0945, 77.6679],
  'Chittorgarh Fort':       [24.8887, 74.6269],
  'Kumbhalgarh Fort':       [25.1484, 73.5878],
  'Mehrangarh Fort':        [26.2980, 73.0188],
  'Amber Fort':             [26.9855, 75.8513],
  'Jaisalmer Fort':         [26.9124, 70.9083],
  'Hawa Mahal':             [26.9239, 75.8267],
  'City Palace Jaipur':     [26.9258, 75.8237],
  'Mysore Palace':          [12.3052, 76.6552],
  'Hampi':                  [15.3350, 76.4600],
  'Konark Sun Temple':      [19.8876, 86.0945],
  'Meenakshi Temple':       [9.9195,  78.1193],
  'Brihadeeswarar Temple':  [10.7828, 79.1318],
  'Khajuraho Temples':      [24.8318, 79.9199],
  'Ajanta Caves':           [20.5519, 75.7033],
  'Ellora Caves':           [20.0258, 75.1780],
  'Sanchi Stupa':           [23.4793, 77.7394],
  'Mahabalipuram':          [12.6269, 80.1927],
  'Gateway of India':       [18.9220, 72.8347],
  'Victoria Memorial':      [22.5448, 88.3426],
  'Gwalior Fort':           [26.2183, 78.1691],
  'Rani ki Vav':            [23.8580, 72.1019],
  'Dholavira':              [23.8877, 70.2167],
  'Lothal':                 [22.5228, 72.2519],
  'Nalanda':                [25.1358, 85.4438],
  'Bodh Gaya':              [24.6961, 84.9913],
  'Varanasi':               [25.3176, 82.9739],
  'Kedarnath Temple':       [30.7352, 79.0669],
  'Badrinath Temple':       [30.7433, 79.4938],
  'Somnath Temple':         [20.8880, 70.4013],
  'Jagannath Temple':       [19.8047, 85.8183],
  'Lingaraja Temple':       [20.2383, 85.8340],
  'Vittala Temple':         [15.3358, 76.4620],
  'Shore Temple':           [12.6165, 80.1993],
  'Cellular Jail':          [11.6683, 92.7378],
  'Tawang Monastery':       [27.5859, 91.8594],
  'Hemis Monastery':        [33.9200, 77.7000],
  'Rumtek Monastery':       [27.3167, 88.6167],
  'Rashtrapati Bhavan':     [28.6143, 77.1993],
  'Chhatrapati Shivaji Terminus': [18.9398, 72.8355],
  'Purana Qila':            [28.6100, 77.2430],
  'Jama Masjid Delhi':      [28.6507, 77.2334],
  'Kamakhya Temple':        [26.1664, 91.7046],
  'Dilwara Temples':        [24.6000, 72.7167],
  'Ranakpur Jain Temple':   [25.1167, 73.4667],
  'Palitana':               [21.5167, 71.8167],
  'Chand Baori':            [27.0100, 76.6000],
  'Orchha':                 [25.3500, 78.6400],
  'Pattadakal':             [15.9500, 75.8167],
  'Aihole':                 [16.0000, 75.8833],
  'Badami':                 [15.9167, 75.6833],
  'Mahabodhi Temple':       [24.6961, 84.9913],
  'Sarnath':                [25.3800, 83.0240],
  'Champaner':              [22.4833, 73.5333],
  'Mandu':                  [22.3500, 75.4000],
  'Bibi Ka Maqbara':        [19.9013, 75.3236],
  'Elephanta Caves':        [18.9633, 72.9315],
  'Daulatabad Fort':        [19.9400, 75.2200],
  'Raigad Fort':            [18.2333, 73.4500],
  'Sindhudurg Fort':        [16.0500, 73.5000],
  'Sinhagad':               [18.3667, 73.7500],
  'Kangra Fort':            [32.0994, 76.2683],
  'Bekal Fort':             [12.3900, 75.0400],
  'Gulbarga Fort':          [17.3333, 76.8167],
  'Cooch Behar Palace':     [26.3500, 89.4500],
  'Mattancherry Palace':    [9.9600,  76.2600],
  'Chowmahalla Palace':     [17.3600, 78.4700],
  'Salar Jung Museum':      [17.3700, 78.4800],
  'Indian Museum':          [22.5580, 88.3510],
  'Albert Hall Museum':     [26.9000, 75.8167],
  'Sun Temple Modhera':     [23.5833, 72.1333],
  'Har Ki Pauri':           [29.9457, 78.1642],
}

function getCoords(monumentName) {
  if (!monumentName) return null
  // Exact match
  if (COORDS[monumentName]) return COORDS[monumentName]
  // Partial match
  const lower = monumentName.toLowerCase()
  for (const [key, val] of Object.entries(COORDS)) {
    if (lower.includes(key.toLowerCase()) || key.toLowerCase().includes(lower)) return val
  }
  return null
}

export default function MonumentMap({ monumentName, location, nearbyMonuments = [] }) {
  const mapRef    = useRef(null)
  const mapInst   = useRef(null)
  const idRef     = useRef(`map-${Math.random().toString(36).slice(2, 8)}`)
  const containerId = idRef.current

  useEffect(() => {
    if (mapInst.current) return // already initialized

    const coords = getCoords(monumentName) || [20.5937, 78.9629] // India center fallback

    // Dynamically import leaflet to avoid SSR issues
    import('leaflet').then(L => {
      // Fix default icon paths
      delete L.Icon.Default.prototype._getIconUrl
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
        iconUrl:       'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
        shadowUrl:     'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
      })

      const container = document.getElementById(containerId)
      if (!container) return

      const map = L.map(containerId, { zoomControl: true, scrollWheelZoom: false }).setView(coords, 13)
      mapInst.current = map

      // Dark tile layer
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 18,
      }).addTo(map)

      // Primary monument marker (gold)
      const goldIcon = L.divIcon({
        html: `<div style="
          width:36px;height:36px;border-radius:50% 50% 50% 0;
          background:linear-gradient(135deg,#D4AF37,#A08020);
          border:3px solid #F0D060;
          box-shadow:0 0 16px rgba(212,175,55,0.7);
          display:flex;align-items:center;justify-content:center;
          font-size:18px;transform:rotate(-45deg);
        "><span style="transform:rotate(45deg)">🏛️</span></div>`,
        className: '',
        iconSize:   [36, 36],
        iconAnchor: [18, 36],
        popupAnchor:[0, -36],
      })

      L.marker(coords, { icon: goldIcon })
        .addTo(map)
        .bindPopup(`
          <div style="font-family:Inter,sans-serif;min-width:160px">
            <p style="font-weight:800;font-size:14px;color:#D4AF37;margin:0 0 4px">${monumentName || 'Monument'}</p>
            ${location ? `<p style="font-size:12px;color:#C8BFA8;margin:0">📍 ${location}</p>` : ''}
          </div>
        `, { maxWidth: 220 })
        .openPopup()

      // Nearby monument markers (teal)
      nearbyMonuments.slice(0, 5).forEach(nm => {
        const nc = getCoords(nm.name || nm)
        if (!nc) return
        const tealIcon = L.divIcon({
          html: `<div style="
            width:28px;height:28px;border-radius:50%;
            background:linear-gradient(135deg,#1A6B7C,#0D4A57);
            border:2px solid #2A9D8F;
            box-shadow:0 0 10px rgba(26,107,124,0.5);
            display:flex;align-items:center;justify-content:center;
            font-size:14px;
          ">🏯</div>`,
          className: '',
          iconSize:   [28, 28],
          iconAnchor: [14, 14],
          popupAnchor:[0, -14],
        })
        L.marker(nc, { icon: tealIcon })
          .addTo(map)
          .bindPopup(`
            <div style="font-family:Inter,sans-serif">
              <p style="font-weight:700;font-size:13px;color:#2A9D8F;margin:0 0 2px">${nm.name || nm}</p>
              ${nm.distance ? `<p style="font-size:11px;color:#C8BFA8;margin:0">📏 ${nm.distance}</p>` : ''}
            </div>
          `, { maxWidth: 180 })
      })

      // Fit bounds if nearby monuments exist
      if (nearbyMonuments.length > 0) {
        const allCoords = [coords, ...nearbyMonuments.slice(0, 5).map(nm => getCoords(nm.name || nm)).filter(Boolean)]
        if (allCoords.length > 1) {
          map.fitBounds(allCoords, { padding: [40, 40], maxZoom: 12 })
        }
      }
    })

    return () => {
      if (mapInst.current) {
        mapInst.current.remove()
        mapInst.current = null
      }
    }
  }, [monumentName])

  return (
    <div className="rounded-xl overflow-hidden border border-[rgba(212,175,55,0.2)]" style={{ height: '280px' }}>
      <div id={containerId} ref={mapRef} style={{ height: '100%', width: '100%' }} />
    </div>
  )
}
