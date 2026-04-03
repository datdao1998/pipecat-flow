import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider } from "@pipecat-ai/client-react";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";
import { VoiceAgent } from "./components/VoiceAgent";
import { Transcript } from "./components/Transcript";
import { config } from "./config";

const client = new PipecatClient({
  transport: new SmallWebRTCTransport({
    iceServers: config.iceServers,
  }),
  enableCam: false,
  enableMic: true,
});

export default function App() {
  return (
    <PipecatClientProvider client={client}>
      <main className="mx-auto flex min-h-screen max-w-2xl flex-col items-center gap-6 p-8">
        <h1 className="text-2xl font-bold text-gray-800">Voice Agent</h1>
        <VoiceAgent />
        <Transcript />
      </main>
    </PipecatClientProvider>
  );
}
