from classifier import RuleBasedClassifier


classifier = RuleBasedClassifier()


def test_pago_classification():
    result = classifier.classify(
        subject="Adjunto comprobante de transferencia de expensas",
        snippet="",
        body="",
    )
    assert result.category == "Pagos"
    assert result.confidence in {"media", "alta"}


def test_proveedores_classification():
    result = classifier.classify(
        subject="Enviamos presupuesto por reparación de bomba de agua",
        snippet="",
        body="",
    )
    assert result.category == "Proveedores"


def test_consorcistas_classification():
    result = classifier.classify(
        subject="Soy propietario del depto 4B y quiero hacer un reclamo por ruidos",
        snippet="",
        body="",
    )
    assert result.category == "Consorcistas"


def test_revisar_manual_for_ambiguous_text():
    result = classifier.classify(
        subject="Buenas tardes, necesito consultar una situación",
        snippet="",
        body="",
    )
    assert result.category == "Revisar_manual"
    assert result.confidence == "baja"
