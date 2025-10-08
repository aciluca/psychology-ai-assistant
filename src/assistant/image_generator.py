from PIL import Image, ImageDraw
from typing import Tuple
from src.utils.config import AppConfig, EmotionConfig

class EmotionImageGenerator:
    """Generatore di immagini per le emozioni"""
    
    def __init__(self, app_config: AppConfig = None, emotion_config: EmotionConfig = None):
        self.app_config = app_config or AppConfig()
        self.emotion_config = emotion_config or EmotionConfig()
    
    def create_emotion_face(self, emotion: str) -> Image.Image:
        """Crea un'immagine del volto che esprime l'emozione"""
        img = Image.new('RGB', self.app_config.IMAGE_SIZE, color='lightblue')
        draw = ImageDraw.Draw(img)
        
        # Colore di sfondo basato sull'emozione
        bg_color = self.emotion_config.EMOTIONS[emotion]['color']
        img = Image.new('RGB', self.app_config.IMAGE_SIZE, color=bg_color)
        draw = ImageDraw.Draw(img)
        
        # Disegna il volto
        self._draw_face(draw, emotion)
        
        return img
    
    def _draw_face(self, draw: ImageDraw.Draw, emotion: str):
        """Disegna le caratteristiche facciali basate sull'emozione"""
        width, height = self.app_config.IMAGE_SIZE
        
        # Volto
        face_color = (255, 220, 177)
        face_margin = 50
        draw.ellipse([
            face_margin, face_margin, 
            width - face_margin, height - face_margin
        ], fill=face_color, outline='black', width=2)
        
        # Occhi
        self._draw_eyes(draw, emotion)
        
        # Bocca
        self._draw_mouth(draw, emotion)
        
        # Sopracciglia
        self._draw_eyebrows(draw, emotion)
    
    def _draw_eyes(self, draw: ImageDraw.Draw, emotion: str):
        """Disegna gli occhi in base all'emozione"""
        width, height = self.app_config.IMAGE_SIZE
        
        # Posizioni occhi base
        left_eye = [width//2 - 30, height//2 - 10, width//2 - 15, height//2 + 5]
        right_eye = [width//2 + 15, height//2 - 10, width//2 + 30, height//2 + 5]
        
        draw.ellipse(left_eye, fill='white', outline='black', width=1)
        draw.ellipse(right_eye, fill='white', outline='black', width=1)
        
        # Pupille
        pupil_offset = self._get_pupil_offset(emotion)
        draw.ellipse([left_eye[0] + 5 + pupil_offset[0], left_eye[1] + 3, 
                     left_eye[0] + 10 + pupil_offset[0], left_eye[1] + 8], fill='black')
        draw.ellipse([right_eye[0] + 5 + pupil_offset[0], right_eye[1] + 3, 
                     right_eye[0] + 10 + pupil_offset[0], right_eye[1] + 8], fill='black')
    
    def _draw_mouth(self, draw: ImageDraw.Draw, emotion: str):
        """Disegna la bocca in base all'emozione"""
        width, height = self.app_config.IMAGE_SIZE
        
        mouth_positions = {
            'felice': ('arc', [width//2 - 30, height//2 + 20, width//2 + 30, height//2 + 50], 0, 180),
            'triste': ('arc', [width//2 - 30, height//2 + 40, width//2 + 30, height//2 + 70], 180, 360),
            'arrabbiato': ('line', [width//2 - 20, height//2 + 35, width//2 + 20, height//2 + 35], 0, 0),
            'sorpreso': ('ellipse', [width//2 - 15, height//2 + 30, width//2 + 15, height//2 + 40], 0, 0),
            'curioso': ('arc', [width//2 - 20, height//2 + 30, width//2 + 20, height//2 + 45], 0, 180),
            'neutro': ('line', [width//2 - 25, height//2 + 35, width//2 + 25, height//2 + 35], 0, 0)
        }
        
        mouth_type, coords, start, end = mouth_positions.get(emotion, mouth_positions['neutro'])
        
        if mouth_type == 'arc':
            draw.arc(coords, start=start, end=end, fill='black', width=3)
        elif mouth_type == 'line':
            draw.line(coords, fill='black', width=3)
        elif mouth_type == 'ellipse':
            draw.ellipse(coords, fill='black')
    
    def _draw_eyebrows(self, draw: ImageDraw.Draw, emotion: str):
        """Disegna le sopracciglia in base all'emozione"""
        width, height = self.app_config.IMAGE_SIZE
        
        eyebrow_positions = {
            'felice': ([width//2 - 35, height//2 - 25, width//2 - 20, height//2 - 20],
                      [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 25]),
            'arrabbiato': ([width//2 - 35, height//2 - 15, width//2 - 20, height//2 - 20],
                          [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 15]),
            'triste': ([width//2 - 35, height//2 - 20, width//2 - 20, height//2 - 25],
                      [width//2 + 20, height//2 - 25, width//2 + 35, height//2 - 20]),
            'neutro': ([width//2 - 35, height//2 - 20, width//2 - 20, height//2 - 20],
                      [width//2 + 20, height//2 - 20, width//2 + 35, height//2 - 20])
        }
        
        left_brow, right_brow = eyebrow_positions.get(emotion, eyebrow_positions['neutro'])
        draw.line(left_brow, fill='black', width=3)
        draw.line(right_brow, fill='black', width=3)
    
    def _get_pupil_offset(self, emotion: str) -> Tuple[int, int]:
        """Restituisce l'offset delle pupille in base all'emozione"""
        offsets = {
            'curioso': (2, 0),
            'sorpreso': (0, -2),
            'triste': (0, 2),
            'felice': (0, -1),
            'arrabbiato': (-1, 0),
            'neutro': (0, 0)
        }
        return offsets.get(emotion, (0, 0))