export interface ClientConfig {
  signalingUrl: string;
  iceServers?: RTCIceServer[];
}

function loadIceServers(): RTCIceServer[] | undefined {
  const raw = import.meta.env.VITE_ICE_SERVERS;
  if (!raw) return undefined;
  try {
    return JSON.parse(raw) as RTCIceServer[];
  } catch {
    console.warn("Failed to parse VITE_ICE_SERVERS, ignoring:", raw);
    return undefined;
  }
}

export const config: ClientConfig = {
  signalingUrl: import.meta.env.VITE_SIGNALING_URL ?? "/api/offer",
  iceServers: loadIceServers(),
};
