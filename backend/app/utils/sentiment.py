from snownlp import SnowNLP
import re
from collections import Counter

class SentimentAnalyzer:
    POSITIVE_WORDS = [
        '好', '棒', '优秀', '满意', '开心', '快乐', '喜欢', '爱', '精彩', '完美',
        '不错', '很好', '太棒了', '厉害', '强大', '优秀', '出色', '卓越', '杰出',
        '愉快', '高兴', '幸福', '满足', '感激', '感谢', '欣赏', '赞美', '夸奖',
        '成功', '胜利', '进步', '提升', '改善', '优化', '创新', '突破', '领先'
    ]
    
    NEGATIVE_WORDS = [
        '差', '坏', '糟糕', '失望', '难过', '伤心', '讨厌', '恨', '垃圾', '废物',
        '不好', '很差', '太差了', '糟糕', '失败', '落后', '退步', '恶化', '糟糕',
        '痛苦', '悲伤', '忧郁', '郁闷', '烦躁', '生气', '愤怒', '不满', '抱怨',
        '批评', '指责', '责怪', '侮辱', '贬低', '轻视', '鄙视', '嫌弃', '厌恶'
    ]
    
    @classmethod
    def analyze(cls, text):
        if not text or not text.strip():
            return {
                'sentiment': 'neutral',
                'confidence': 0.5,
                'positive_words': [],
                'negative_words': [],
                'text_length': 0
            }
        
        text_length = len(text.strip())
        
        try:
            s = SnowNLP(text)
            sentiment_score = s.sentiments
        except Exception as e:
            sentiment_score = 0.5
        
        positive_words = cls.extract_keywords(text, cls.POSITIVE_WORDS)
        negative_words = cls.extract_keywords(text, cls.NEGATIVE_WORDS)
        
        if sentiment_score > 0.6:
            sentiment = 'positive'
        elif sentiment_score < 0.4:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        confidence = sentiment_score if sentiment == 'positive' else (1 - sentiment_score if sentiment == 'negative' else 0.5)
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'sentiment_score': sentiment_score,
            'positive_words': positive_words,
            'negative_words': negative_words,
            'text_length': text_length
        }
    
    @classmethod
    def extract_keywords(cls, text, keyword_list):
        found = []
        for word in keyword_list:
            if word in text:
                count = text.count(word)
                found.extend([word] * count)
        return found
    
    @classmethod
    def get_word_frequency(cls, texts, top_n=50):
        all_words = []
        for text in texts:
            try:
                s = SnowNLP(text)
                words = s.words
                all_words.extend([w for w in words if len(w) > 1])
            except:
                pass
        
        word_counts = Counter(all_words)
        return word_counts.most_common(top_n)
    
    @classmethod
    def batch_analyze(cls, text_list):
        results = []
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for text in text_list:
            result = cls.analyze(text)
            results.append({
                'text': text,
                **result
            })
            
            if result['sentiment'] == 'positive':
                positive_count += 1
            elif result['sentiment'] == 'negative':
                negative_count += 1
            else:
                neutral_count += 1
        
        return {
            'results': results,
            'summary': {
                'total': len(results),
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count,
                'positive_rate': round(positive_count / len(results) * 100, 2) if results else 0,
                'negative_rate': round(negative_count / len(results) * 100, 2) if results else 0,
                'neutral_rate': round(neutral_count / len(results) * 100, 2) if results else 0
            }
        }
