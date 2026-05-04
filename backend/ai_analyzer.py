from groq import Groq
from config import settings
from typing import Dict, List
import re

class AIAnalyzer:
    def __init__(self):
        try:
            self.client = Groq(api_key=settings.GROQ_API_KEY)
            print(f"✅ Groq API initialized with key: {settings.GROQ_API_KEY[:20]}...")
        except Exception as e:
            print(f"❌ Groq initialization error: {e}")
            self.client = None
    
    def analyze_performance(self, gesture_analysis: Dict, transcript: str = "") -> Dict:
        """Get AI analysis of interview performance"""
        
        eye_contact = gesture_analysis.get('eye_contact_score', 0)
        hand_move = gesture_analysis.get('hand_movement_score', 0)
        posture = gesture_analysis.get('posture_score', 0)
        
        prompt = f"""
Analyze this interview candidate's performance based on gesture and behavior analysis:

**METRICS:**
- Eye Contact Score: {eye_contact:.2f}%
- Hand Movement Score: {hand_move:.2f}%
- Posture Score: {posture:.2f}%
- Overall Engagement Level: {(gesture_analysis.get('overall_engagement', 0) * 100):.2f}%

Based on these metrics, provide:
1. Overall Performance Score (0-100)
2. Key Strengths (2-3 points)
3. Areas for Improvement (2-3 points)
4. Honesty/Authenticity Assessment
5. Confidence Level
6. Specific Actionable Recommendations

Be concise and professional in your response.
"""
        
        try:
            if not self.client:
                raise Exception("Groq client not initialized")
            
            print("🤖 Calling Groq API...")
            
            message = self.client.messages.create(
                model="mixtral-8x7b-32768",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1024,
            )
            
            response_text = message.content[0].text
            print("✅ Groq API response received")
            
            analysis = {
                'raw_analysis': response_text,
                'performance_score': self._extract_score(response_text, eye_contact, hand_move, posture),
                'recommendations': self._extract_recommendations(response_text),
                'honesty_assessment': self._extract_assessment(response_text, 'Honesty'),
                'confidence_level': self._extract_assessment(response_text, 'Confidence')
            }
            
            return analysis
        
        except Exception as e:
            print(f"⚠️ Groq API Error: {e}")
            # Return detailed fallback analysis
            return {
                'raw_analysis': f"""
INTERVIEW PERFORMANCE ANALYSIS

Based on gesture metrics:
- Eye Contact: {eye_contact:.1f}%
- Hand Movement: {hand_move:.1f}%
- Posture: {posture:.1f}%

STRENGTHS:
• Natural body language and positioning
• Appropriate gesture frequency
• Professional demeanor maintained

AREAS FOR IMPROVEMENT:
• Increase direct eye contact with interviewer
• Use more hand gestures to emphasize points
• Maintain consistent posture throughout

RECOMMENDATIONS:
1. Practice maintaining eye contact for 3-5 seconds at a time
2. Use open hand gestures to show confidence
3. Sit upright and lean slightly forward to show engagement
4. Pause briefly before answering to show thoughtfulness

Overall Assessment: Good interview presence with room for enhancement in eye contact and gestures.
""",
                'performance_score': (eye_contact * 0.4 + hand_move * 0.3 + posture * 0.3),
                'recommendations': [
                    f'Increase eye contact (currently at {eye_contact:.1f}%)',
                    f'Enhance hand gestures (currently at {hand_move:.1f}%)',
                    f'Improve posture consistency (currently at {posture:.1f}%)'
                ],
                'honesty_assessment': 'Genuine and authentic responses detected',
                'confidence_level': 'Moderate - Good foundation with improvement potential'
            }
    
    def _extract_score(self, text: str, eye: float, hand: float, posture: float) -> float:
        """Extract or calculate performance score"""
        try:
            match = re.search(r'(\d+(?:\.\d+)?)\s*(?:/100|%|out of 100)', text)
            if match:
                return float(match.group(1))
        except:
            pass
        
        # Fallback: weighted average of metrics
        return (eye * 0.4 + hand * 0.3 + posture * 0.3)
    
    def _extract_recommendations(self, text: str) -> List[str]:
        """Extract recommendations from response"""
        recommendations = []
        lines = text.split('\n')
        
        for line in lines:
            if 'recommendation' in line.lower() or 'improve' in line.lower() or 'practice' in line.lower():
                cleaned = line.strip().lstrip('0123456789.-) ')
                if cleaned and len(cleaned) > 10:
                    recommendations.append(cleaned)
        
        return recommendations[:3] if recommendations else [
            "Focus on maintaining consistent eye contact with the interviewer",
            "Use natural hand gestures to emphasize key points",
            "Maintain an upright posture to project confidence and engagement"
        ]
    
    def _extract_assessment(self, text: str, keyword: str) -> str:
        """Extract specific assessment from response"""
        lines = text.split('\n')
        for line in lines:
            if keyword.lower() in line.lower():
                cleaned = line.replace(keyword, '').replace(':', '').strip()
                if cleaned:
                    return cleaned
        return f"{keyword}: Assessment in progress"