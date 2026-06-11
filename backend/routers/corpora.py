import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Corpus, Sentence, DepAnnotation
from ..schemas import CorpusCreate, CorpusResponse, SentenceCreate, SentenceResponse, ArcInput

router = APIRouter(prefix="/api/corpora", tags=["corpora"])


@router.get("", response_model=list[CorpusResponse])
def list_corpora(db: Session = Depends(get_db)):
    return db.query(Corpus).all()


@router.post("", response_model=CorpusResponse)
def create_corpus(data: CorpusCreate, db: Session = Depends(get_db)):
    corpus = Corpus(name=data.name)
    db.add(corpus)
    db.commit()
    db.refresh(corpus)
    return corpus


@router.get("/{corpus_id}/sentences", response_model=list[SentenceResponse])
def list_sentences(corpus_id: int, db: Session = Depends(get_db)):
    corpus = db.query(Corpus).filter(Corpus.id == corpus_id).first()
    if not corpus:
        raise HTTPException(status_code=404, detail="语料库不存在")
    sentences = db.query(Sentence).filter(Sentence.corpus_id == corpus_id).all()
    return [
        SentenceResponse(id=s.id, text=s.text, tokens=json.loads(s.tokens))
        for s in sentences
    ]


@router.post("/{corpus_id}/sentences", response_model=SentenceResponse)
def add_sentence(corpus_id: int, data: SentenceCreate, db: Session = Depends(get_db)):
    corpus = db.query(Corpus).filter(Corpus.id == corpus_id).first()
    if not corpus:
        raise HTTPException(status_code=404, detail="语料库不存在")
    sentence = Sentence(
        corpus_id=corpus_id,
        text=data.text,
        tokens=json.dumps(data.tokens)
    )
    db.add(sentence)
    db.commit()
    db.refresh(sentence)
    return SentenceResponse(id=sentence.id, text=sentence.text, tokens=data.tokens)


@router.post("/{corpus_id}/sentences/{sentence_id}/annotations")
def add_annotations(
    corpus_id: int, sentence_id: int,
    arcs: list[ArcInput],
    db: Session = Depends(get_db)
):
    sentence = db.query(Sentence).filter(
        Sentence.id == sentence_id, Sentence.corpus_id == corpus_id
    ).first()
    if not sentence:
        raise HTTPException(status_code=404, detail="句子不存在")

    db.query(DepAnnotation).filter(DepAnnotation.sentence_id == sentence_id).delete()
    for arc in arcs:
        db.add(DepAnnotation(
            sentence_id=sentence_id,
            head_index=arc.head,
            dep_index=arc.dep,
            relation=arc.relation
        ))
    db.commit()
    return {"message": "标注已保存"}


@router.delete("/{corpus_id}")
def delete_corpus(corpus_id: int, db: Session = Depends(get_db)):
    corpus = db.query(Corpus).filter(Corpus.id == corpus_id).first()
    if not corpus:
        raise HTTPException(status_code=404, detail="语料库不存在")
    db.delete(corpus)
    db.commit()
    return {"message": "已删除"}
