# Katkı rehberi

1. Kurulum için [README](README.md#yerel-kurulum) adımlarını izleyin.
2. Değişikliği ayrı bir dalda yapın ve testleri çalıştırın: `python -m pytest -q`.
3. Commit mesajlarında kısa bir tür öneki kullanın: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
4. PR açın; CI geçmeden birleştirme yapılmaz.

## Kurallar

- Örnek, fixture ve ekran görüntülerinde yalnız sentetik veri kullanın. Gerçek kişisel veri içeren katkılar kabul edilmez.
- `data/recall-v1` ölçüm seti kilitlidir. `src/` altındaki tespit kodunu değiştirirseniz `tests/unit/test_recall_dataset.py` bunu yakalar; bu durumda ölçümün yeniden yapılması gerekir.
- Yeni tespit kuralı eklerken olumlu ve olumsuz örneklerle birim testi ekleyin.
