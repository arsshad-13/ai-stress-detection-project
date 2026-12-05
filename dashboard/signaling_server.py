import asyncio
from flask import Flask, request, jsonify
from flask_cors import CORS
from aiortc import RTCPeerConnection, RTCSessionDescription

app = Flask(__name__)
CORS(app)

pcs = {}  # Dictionary to store peer connections per session

@app.route('/offer', methods=['POST'])
def offer():
    offer_data = request.json['offer']
    session_id = request.json.get('session_id', 'default')

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def handle_offer():
        pc = RTCPeerConnection()
        pcs[session_id] = pc

        await pc.setRemoteDescription(RTCSessionDescription(
            sdp=offer_data['sdp'], type=offer_data['type']
        ))

        await pc.setLocalDescription(await pc.createAnswer())

        return jsonify({
            'answer': {
                'sdp': pc.localDescription.sdp,
                'type': pc.localDescription.type
            }
        })

    return loop.run_until_complete(handle_offer())

@app.route('/candidate', methods=['POST'])
def candidate():
    session_id = request.json.get('session_id', 'default')
    candidate_data = request.json['candidate']

    pc = pcs.get(session_id)
    if not pc:
        return jsonify({'error': 'PeerConnection not found'}), 404

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def handle_candidate():
        await pc.addIceCandidate(candidate_data)
        return jsonify({'status': 'ok'})

    return loop.run_until_complete(handle_candidate())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
