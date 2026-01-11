"""
Web-based Interview Application - WORKING VERSION
"""
import asyncio
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO
from datetime import datetime
import os
from pathlib import Path

from src.config import Settings, TemplateLoader
from src.llm import LLMFactory
from src.speech import AzureSpeechToText, AzureTextToSpeech
from src.interview import ConversationManager, QuestionGenerator
from src.assessment import Rubric, Assessor
from src.reports import ReportGenerator
from src.utils import setup_logger

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
socketio = SocketIO(app, cors_allowed_origins="*")

active_interviews = {}
settings = Settings.from_env()
setup_logger(settings.log_level)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/interview')
def interview():
    return render_template('interview.html')

@app.route('/mic-test')
def mic_test():
    return render_template('mic_test.html')

@app.route('/api/start-interview', methods=['POST'])
def start_interview():
    try:
        data = request.json
        candidate_name = data.get('candidate_name')
        position = data.get('position')
        template_name = data.get('template', 'backend-engineer')
        
        session_id = f"web_{candidate_name}_{int(datetime.now().timestamp())}"
        
        template_loader = TemplateLoader(settings.storage.templates_dir)
        template = template_loader.load_interview_template(template_name)
        
        rubric = Rubric(name=template.name, dimensions={}, weights={})
        for dim in template.rubric_dimensions:
            rubric.add_dimension(dim.name, dim.scoring_guide, dim.weight)
        
        llm_provider = LLMFactory.create_provider(settings.llm)
        
        speech_to_text = AzureSpeechToText(
            subscription_key=settings.speech.azure_speech_key,
            region=settings.speech.azure_speech_region,
            language=settings.speech.language_code
        )
        text_to_speech = AzureTextToSpeech(
            subscription_key=settings.speech.azure_speech_key,
            region=settings.speech.azure_speech_region,
            language=settings.speech.language_code,
            voice_name=settings.speech.voice_name
        )
        
        active_interviews[session_id] = {
            'candidate_name': candidate_name,
            'position': position,
            'template': template,
            'rubric': rubric,
            'llm_provider': llm_provider,
            'speech_to_text': speech_to_text,
            'text_to_speech': text_to_speech,
            'conversation_manager': ConversationManager(),
            'question_generator': QuestionGenerator(llm_provider, template),
            'assessor': Assessor(llm_provider, rubric),
            'current_section': 0,
            'current_question': 0,
            'start_time': datetime.now()
        }
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'template_name': template.name,
            'sections': len(template.sections)
        })
    
    except Exception as e:
        print(f"Error starting interview: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-question/<session_id>', methods=['GET'])
def get_question(session_id):
    try:
        if session_id not in active_interviews:
            return jsonify({'success': False, 'error': 'Invalid session'}), 404
        
        interview = active_interviews[session_id]
        template = interview['template']
        
        section_idx = interview['current_section']
        question_idx = interview['current_question']
        
        # Check if all sections completed
        if section_idx >= len(template.sections):
            return jsonify({
                'success': True,
                'completed': True,
                'message': 'Interview completed!'
            })
        
        # Get current section (it's a dict)
        section = template.sections[section_idx]
        questions = section['questions']
        
        # Check if all questions in current section completed
        if question_idx >= len(questions):
            interview['current_section'] += 1
            interview['current_question'] = 0
            return get_question(session_id)
        
        # Get current question (it's a dict)
        question = questions[question_idx]
        
        # Generate audio for question
        audio_data = None
        try:
            tts = interview['text_to_speech']
            audio_bytes = await_sync(tts.synthesize_speech(question['text']))
            if audio_bytes:
                import base64
                audio_data = base64.b64encode(audio_bytes).decode('utf-8')
        except Exception as e:
            print(f"Audio generation error: {e}")
        
        return jsonify({
            'success': True,
            'completed': False,
            'section': section['name'],
            'question': question['text'],
            'question_number': question_idx + 1,
            'total_questions': len(questions),
            'duration_minutes': question.get('duration_minutes', 3),
            'audio': audio_data
        })
    
    except Exception as e:
        print(f"Error getting question: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/submit-answer', methods=['POST'])
def submit_answer():
    try:
        data = request.json
        session_id = data.get('session_id')
        answer = data.get('answer')
        
        if session_id not in active_interviews:
            return jsonify({'success': False, 'error': 'Invalid session'}), 404
        
        interview = active_interviews[session_id]
        template = interview['template']
        
        section_idx = interview['current_section']
        question_idx = interview['current_question']
        
        section = template.sections[section_idx]
        questions = section['questions']
        question = questions[question_idx]
        
        # Store conversation
        interview['conversation_manager'].set_section(section['name'])
        interview['conversation_manager'].add_turn(
            role="assistant",
            content=question['text'],
            metadata={'section': section['name']}
        )
        interview['conversation_manager'].add_turn(
            role="user",
            content=answer,
            metadata={'section': section['name']}
        )
        
        # Assess response (with rate limit handling)
        assessor = interview['assessor']
        dimension = question['dimension']
        
        try:
            assessment = await_sync(assessor.assess_response(
                question['text'],
                answer,
                dimension
            ))
        except Exception as e:
            if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e):
                print(f"Gemini rate limit hit, skipping assessment")
                assessment = {
                    'score': 0,
                    'feedback': 'Assessment skipped due to API rate limit',
                    'note': 'Please wait a few minutes and try again'
                }
            else:
                raise
        
        # Move to next question
        interview['current_question'] += 1
        
        return jsonify({
            'success': True,
            'assessment': assessment,
            'next_available': True
        })
    
    except Exception as e:
        print(f"Error submitting answer: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/transcribe-audio', methods=['POST'])
def transcribe_audio():
    try:
        session_id = request.form.get('session_id')
        audio_file = request.files.get('audio')
        
        if session_id not in active_interviews:
            return jsonify({'success': False, 'error': 'Invalid session'}), 404
        
        interview = active_interviews[session_id]
        stt = interview['speech_to_text']
        
        # Save audio file temporarily
        temp_webm = f"temp_audio_{session_id}.webm"
        temp_wav = f"temp_audio_{session_id}.wav"
        audio_file.save(temp_webm)
        
        # Check file size
        import os
        webm_size = os.path.getsize(temp_webm)
        print(f"Received audio file: {webm_size} bytes")
        
        try:
            # Convert WebM to WAV using ffmpeg
            import subprocess
            
            result = subprocess.run([
                'ffmpeg', 
                '-i', temp_webm,
                '-ar', '16000',           # 16kHz sample rate (Azure requirement)
                '-ac', '1',               # mono
                '-acodec', 'pcm_s16le',   # PCM 16-bit little-endian
                '-f', 'wav',              # Force WAV format
                '-bitexact',              # Ensure consistent output
                '-y',                     # overwrite
                temp_wav
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"FFmpeg error: {result.stderr}")
                transcript = ""
            else:
                wav_size = os.path.getsize(temp_wav)
                print(f"Converted WAV file: {wav_size} bytes")
                print(f"FFmpeg output: {result.stderr[-200:]}")  # Last 200 chars
                
                # Check if WAV file has actual audio content
                if wav_size < 1000:
                    print("WAV file too small, likely empty")
                    transcript = ""
                else:
                    # Analyze audio level
                    try:
                        import wave
                        import struct
                        with wave.open(temp_wav, 'rb') as wav_file:
                            frames = wav_file.readframes(wav_file.getnframes())
                            samples = struct.unpack(f'{len(frames)//2}h', frames)
                            max_amplitude = max(abs(s) for s in samples)
                            avg_amplitude = sum(abs(s) for s in samples) / len(samples)
                            print(f"Audio levels - Max: {max_amplitude}, Avg: {avg_amplitude:.1f}")
                            
                            # Check if audio is too quiet (likely silence)
                            if max_amplitude < 100:
                                print("Audio too quiet - likely silence or no microphone input")
                                transcript = ""
                            else:
                                # Now use Azure Speech with the WAV file
                                transcript = await_sync(stt.transcribe_audio_file(temp_wav))
                                print(f"Transcription result: '{transcript}'")
                    except Exception as e:
                        print(f"Audio analysis error: {e}")
                        # Try transcription anyway
                        transcript = await_sync(stt.transcribe_audio_file(temp_wav))
                        print(f"Transcription result: '{transcript}'")
        
        except Exception as e:
            print(f"Error with audio conversion: {e}")
            transcript = ""
        
        finally:
            if os.path.exists(temp_webm):
                os.remove(temp_webm)
            if os.path.exists(temp_wav):
                os.remove(temp_wav)
        
        note = None
        if not transcript:
            note = 'Voice not detected. Please speak louder and closer to your microphone, or type your answer.'
        
        return jsonify({
            'success': True,
            'transcript': transcript,
            'note': note
        })
    
    except Exception as e:
        print(f"Error transcribing audio: {e}")
        return jsonify({
            'success': True,
            'transcript': '',
            'note': 'Please type your answer'
        })

@app.route('/api/finish-interview/<session_id>', methods=['POST'])
def finish_interview(session_id):
    try:
        if session_id not in active_interviews:
            return jsonify({'success': False, 'error': 'Invalid session'}), 404
        
        interview = active_interviews[session_id]
        
        assessor = interview['assessor']
        conversation_history = interview['conversation_manager'].get_history()
        overall_assessment = await_sync(assessor.assess_overall(conversation_history))
        
        report_generator = ReportGenerator(settings.storage.reports_dir)
        
        assessment_data = {
            'candidate_name': interview['candidate_name'],
            'position': interview['position'],
            'date': interview['start_time'].isoformat(),
            'duration': (datetime.now() - interview['start_time']).total_seconds() / 60,
            'transcript': interview['conversation_manager'].export_transcript(),
            'dimension_scores': interview['rubric'].get_all_scores(),
            'overall_assessment': overall_assessment
        }
        
        report_path = report_generator.generate_report(
            assessment_data,
            interview['candidate_name'],
            format='html'
        )
        
        del active_interviews[session_id]
        
        return jsonify({
            'success': True,
            'report_path': str(report_path),
            'assessment': overall_assessment
        })
    
    except Exception as e:
        print(f"Error finishing interview: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

def await_sync(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(coro)

if __name__ == '__main__':
    print("Starting AI Interview Web Server...")
    print("Open http://localhost:5000 in your browser")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
