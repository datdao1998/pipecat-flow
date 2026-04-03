import { useCallback, useEffect, useState } from "react";
import { RTVIEvent, TransportState } from "@pipecat-ai/client-js";
import {
  usePipecatClient,
  usePipecatClientTransportState,
  useRTVIClientEvent,
} from "@pipecat-ai/client-react";
import { config } from "../config";

export interface UseVoiceAgentReturn {
  connect: () => Promise<void>;
  disconnect: () => Promise<void>;
  isConnected: boolean;
  connectionStatus: TransportState;
  error: string | null;
}

export function useVoiceAgent(): UseVoiceAgentReturn {
  const client = usePipecatClient();
  const transportState = usePipecatClientTransportState();
  const [error, setError] = useState<string | null>(null);

  const isConnected =
    transportState === "connected" || transportState === "ready";

  // Listen for transport state changes to clear errors on successful connection
  useRTVIClientEvent(
    RTVIEvent.TransportStateChanged,
    useCallback((state: TransportState) => {
      if (state === "connected" || state === "ready") {
        setError(null);
      }
    }, [])
  );

  const connect = useCallback(async () => {
    setError(null);
    try {
      await client.connect({ webrtcUrl: config.signalingUrl });
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Connection failed";
      setError(message);
    }
  }, [client]);

  const disconnect = useCallback(async () => {
    try {
      await client.disconnect();
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Disconnect failed";
      setError(message);
    }
  }, [client]);

  // Cleanup on unmount — disconnect if still connected
  useEffect(() => {
    return () => {
      if (
        client.transportState === "connected" ||
        client.transportState === "ready"
      ) {
        client.disconnect().catch(() => {});
      }
    };
  }, [client]);

  return {
    connect,
    disconnect,
    isConnected,
    connectionStatus: transportState,
    error,
  };
}
