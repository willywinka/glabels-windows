#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "src").resolve()

def read(rel):
    p = ROOT / rel
    if not p.exists():
        raise RuntimeError(f"missing source file: {p}")
    return p, p.read_text(encoding="utf-8")

def write(p, text):
    p.write_text(text, encoding="utf-8")

def insert_after(text, needle, addition, label):
    if addition.strip() in text:
        print(f"[skip] {label} already present")
        return text
    pos = text.find(needle)
    if pos < 0:
        raise RuntimeError(f"{label}: anchor not found: {needle!r}")
    pos += len(needle)
    print(f"[ok] {label}")
    return text[:pos] + addition + text[pos:]

def function_slice(text, signature, next_signature=None):
    start = text.find(signature)
    if start < 0:
        raise RuntimeError(f"function not found: {signature}")
    if next_signature:
        end = text.find(next_signature, start + len(signature))
        if end < 0:
            raise RuntimeError(f"next function not found after {signature}: {next_signature}")
    else:
        end = len(text)
    return start, end

def insert_after_in_function(text, signature, needle, addition, label, next_signature=None):
    if addition.strip() in text:
        print(f"[skip] {label} already present")
        return text
    start, end = function_slice(text, signature, next_signature)
    sub = text[start:end]
    pos = sub.find(needle)
    if pos < 0:
        raise RuntimeError(f"{label}: anchor not found inside {signature}: {needle!r}")
    pos = start + pos + len(needle)
    print(f"[ok] {label}")
    return text[:pos] + addition + text[pos:]

p, text = read("glabels/ObjectEditor.cpp")

include_block = """
#include <QCheckBox>
#include <QComboBox>
#include <QDoubleSpinBox>
#include <QFontComboBox>
#include <QHBoxLayout>"""
if "#include <QFontComboBox>" not in text:
    text = insert_after(text, "#include <QFileDialog>", include_block, "ObjectEditor includes")

constructor_code = r"""
                //
                // Human-readable barcode text controls.
                //
                auto* barcodeFontFamilyCombo = new QFontComboBox( barcodePage );
                barcodeFontFamilyCombo->setObjectName( "barcodeFontFamilyCombo" );
                formLayout_6->addRow( tr("Font:"), barcodeFontFamilyCombo );

                auto* barcodeFontSizeSpin = new QDoubleSpinBox( barcodePage );
                barcodeFontSizeSpin->setObjectName( "barcodeFontSizeSpin" );
                barcodeFontSizeSpin->setDecimals( 1 );
                barcodeFontSizeSpin->setRange( 1.0, 200.0 );
                barcodeFontSizeSpin->setSingleStep( 0.5 );
                barcodeFontSizeSpin->setSuffix( " pt" );
                barcodeFontSizeSpin->setValue( 10.0 );
                formLayout_6->addRow( tr("Size:"), barcodeFontSizeSpin );

                auto* barcodeFontStyleWidget = new QWidget( barcodePage );
                auto* barcodeFontStyleLayout = new QHBoxLayout( barcodeFontStyleWidget );
                barcodeFontStyleLayout->setContentsMargins( 0, 0, 0, 0 );

                auto* barcodeFontBoldCheck = new QCheckBox( tr("Bold"), barcodeFontStyleWidget );
                barcodeFontBoldCheck->setObjectName( "barcodeFontBoldCheck" );
                auto* barcodeFontItalicCheck = new QCheckBox( tr("Italic"), barcodeFontStyleWidget );
                barcodeFontItalicCheck->setObjectName( "barcodeFontItalicCheck" );
                auto* barcodeFontUnderlineCheck = new QCheckBox( tr("Underline"), barcodeFontStyleWidget );
                barcodeFontUnderlineCheck->setObjectName( "barcodeFontUnderlineCheck" );

                barcodeFontStyleLayout->addWidget( barcodeFontBoldCheck );
                barcodeFontStyleLayout->addWidget( barcodeFontItalicCheck );
                barcodeFontStyleLayout->addWidget( barcodeFontUnderlineCheck );
                formLayout_6->addRow( tr("Style:"), barcodeFontStyleWidget );

                auto* barcodeTextAlignCombo = new QComboBox( barcodePage );
                barcodeTextAlignCombo->setObjectName( "barcodeTextAlignCombo" );
                barcodeTextAlignCombo->addItem( tr("Left"), int(Qt::AlignLeft) );
                barcodeTextAlignCombo->addItem( tr("Center"), int(Qt::AlignHCenter) );
                barcodeTextAlignCombo->addItem( tr("Right"), int(Qt::AlignRight) );
                barcodeTextAlignCombo->setCurrentIndex( 1 );
                formLayout_6->addRow( tr("Alignment:"), barcodeTextAlignCombo );

                auto* barcodeTextGapSpin = new QDoubleSpinBox( barcodePage );
                barcodeTextGapSpin->setObjectName( "barcodeTextGapSpin" );
                barcodeTextGapSpin->setDecimals( 2 );
                barcodeTextGapSpin->setRange( -50.0, 50.0 );
                barcodeTextGapSpin->setSingleStep( 0.25 );
                barcodeTextGapSpin->setSuffix( " pt" );
                barcodeTextGapSpin->setValue( 1.0 );
                formLayout_6->addRow( tr("Text distance:"), barcodeTextGapSpin );

                connect( barcodeFontFamilyCombo, SIGNAL(currentFontChanged(QFont)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeFontSizeSpin, SIGNAL(valueChanged(double)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeFontBoldCheck, SIGNAL(toggled(bool)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeFontItalicCheck, SIGNAL(toggled(bool)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeFontUnderlineCheck, SIGNAL(toggled(bool)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeTextAlignCombo, SIGNAL(currentIndexChanged(int)),
                         this, SLOT(onBarcodeControlsChanged()) );
                connect( barcodeTextGapSpin, SIGNAL(valueChanged(double)),
                         this, SLOT(onBarcodeControlsChanged()) );
"""
text = insert_after_in_function(
    text,
    "ObjectEditor::ObjectEditor( QWidget *parent )",
    "                setupUi( this );",
    constructor_code,
    "create barcode font controls",
    "        void ObjectEditor::setModel(",
)

load_code = r"""
                        auto* barcodeFontFamilyCombo =
                                barcodePage->findChild<QFontComboBox*>("barcodeFontFamilyCombo");
                        auto* barcodeFontSizeSpin =
                                barcodePage->findChild<QDoubleSpinBox*>("barcodeFontSizeSpin");
                        auto* barcodeFontBoldCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontBoldCheck");
                        auto* barcodeFontItalicCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontItalicCheck");
                        auto* barcodeFontUnderlineCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontUnderlineCheck");
                        auto* barcodeTextAlignCombo =
                                barcodePage->findChild<QComboBox*>("barcodeTextAlignCombo");
                        auto* barcodeTextGapSpin =
                                barcodePage->findChild<QDoubleSpinBox*>("barcodeTextGapSpin");

                        barcodeFontFamilyCombo->setCurrentFont( QFont( mObject->fontFamily() ) );
                        barcodeFontSizeSpin->setValue( mObject->fontSize() );
                        barcodeFontBoldCheck->setChecked( mObject->fontWeight() == QFont::Bold );
                        barcodeFontItalicCheck->setChecked( mObject->fontItalicFlag() );
                        barcodeFontUnderlineCheck->setChecked( mObject->fontUnderlineFlag() );

                        const int barcodeAlignIndex =
                                barcodeTextAlignCombo->findData( int(mObject->textHAlign()) );
                        barcodeTextAlignCombo->setCurrentIndex(
                                barcodeAlignIndex >= 0 ? barcodeAlignIndex : 1 );

                        auto* barcodeObject =
                                dynamic_cast<model::ModelBarcodeObject*>( mObject );
                        if ( barcodeObject )
                        {
                                barcodeTextGapSpin->setValue( barcodeObject->bcTextGap() );
                        }
"""
text = insert_after_in_function(
    text,
    "        void ObjectEditor::loadBarcodePage()",
    "                        barcodeChecksumCheck->setChecked( csFlag );",
    load_code,
    "load barcode font controls",
    "        void ObjectEditor::loadShadowPage()",
)

change_code = r"""
                        auto* barcodeFontFamilyCombo =
                                barcodePage->findChild<QFontComboBox*>("barcodeFontFamilyCombo");
                        auto* barcodeFontSizeSpin =
                                barcodePage->findChild<QDoubleSpinBox*>("barcodeFontSizeSpin");
                        auto* barcodeFontBoldCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontBoldCheck");
                        auto* barcodeFontItalicCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontItalicCheck");
                        auto* barcodeFontUnderlineCheck =
                                barcodePage->findChild<QCheckBox*>("barcodeFontUnderlineCheck");
                        auto* barcodeTextAlignCombo =
                                barcodePage->findChild<QComboBox*>("barcodeTextAlignCombo");
                        auto* barcodeTextGapSpin =
                                barcodePage->findChild<QDoubleSpinBox*>("barcodeTextGapSpin");

                        mObject->setFontFamily( barcodeFontFamilyCombo->currentFont().family() );
                        mObject->setFontSize( barcodeFontSizeSpin->value() );
                        mObject->setFontWeight(
                                barcodeFontBoldCheck->isChecked() ? QFont::Bold : QFont::Normal );
                        mObject->setFontItalicFlag( barcodeFontItalicCheck->isChecked() );
                        mObject->setFontUnderlineFlag( barcodeFontUnderlineCheck->isChecked() );
                        mObject->setTextHAlign(
                                Qt::Alignment( barcodeTextAlignCombo->currentData().toInt() ) );

                        auto* barcodeObject =
                                dynamic_cast<model::ModelBarcodeObject*>( mObject );
                        if ( barcodeObject )
                        {
                                barcodeObject->setBcTextGap( barcodeTextGapSpin->value() );
                        }
"""
text = insert_after_in_function(
    text,
    "        void ObjectEditor::onBarcodeControlsChanged()",
    "                        mObject->setBcChecksumFlag( csFlag );",
    change_code,
    "save barcode font controls to model",
    "        void ObjectEditor::onBarcodeInsertFieldKeySelected(",
)

write(p, text)

p, text = read("model/ModelBarcodeObject.cpp")

if "#include <QFontMetricsF>" not in text:
    text = insert_after(text, "#include <QDebug>", "\n#include <QFontMetricsF>", "QFontMetricsF include")
if "#include <QTextLayout>" not in text:
    text = insert_after(text, "#include <QFontMetricsF>", "\n#include <QTextLayout>", "QTextLayout include")
if "#include <algorithm>" not in text:
    text = insert_after(text, '#include "glbarcode/QtRenderer.hpp"', "\n#include <algorithm>", "algorithm include")

copy_code = r"""
                mTextFontFamily        = object->mTextFontFamily;
                mTextFontSize          = object->mTextFontSize;
                mTextFontWeight        = object->mTextFontWeight;
                mTextFontItalicFlag    = object->mTextFontItalicFlag;
                mTextFontUnderlineFlag = object->mTextFontUnderlineFlag;
                mTextHAlign            = object->mTextHAlign;
                mTextGap               = object->mTextGap;
"""
text = insert_after_in_function(
    text,
    "ModelBarcodeObject::ModelBarcodeObject( const ModelBarcodeObject* object )",
    "                mBcColorNode    = object->mBcColorNode;",
    copy_code,
    "copy barcode font properties",
    "        ///\n        /// Clone",
)
write(p, text)

p, text = read("model/XmlLabelCreator.cpp")
creator_code = r"""
                XmlUtil::setStringAttr( node, "font_family", object->fontFamily() );
                XmlUtil::setDoubleAttr( node, "font_size", object->fontSize() );
                XmlUtil::setWeightAttr( node, "font_weight", object->fontWeight() );
                XmlUtil::setBoolAttr( node, "font_italic", object->fontItalicFlag() );
                XmlUtil::setBoolAttr( node, "font_underline", object->fontUnderlineFlag() );
                XmlUtil::setAlignmentAttr( node, "align", object->textHAlign() );
                XmlUtil::setDoubleAttr( node, "text_gap", object->bcTextGap() );
"""
text = insert_after_in_function(
    text,
    "void XmlLabelCreator::createObjectBarcodeNode(",
    '                XmlUtil::setBoolAttr( node, "checksum", object->bcChecksumFlag() );',
    creator_code,
    "serialize barcode font properties",
    "        void XmlLabelCreator::createObjectTextNode(",
)
write(p, text)

p, text = read("model/XmlLabelParser.cpp")
parser_attrs = r"""
                QString       fontFamily        = XmlUtil::getStringAttr( node, "font_family", "Sans" );
                double        fontSize          = XmlUtil::getDoubleAttr( node, "font_size", 10.0 );
                QFont::Weight fontWeight        =
                        XmlUtil::getWeightAttr( node, "font_weight", QFont::Normal );
                bool          fontItalicFlag    =
                        XmlUtil::getBoolAttr( node, "font_italic", false );
                bool          fontUnderlineFlag =
                        XmlUtil::getBoolAttr( node, "font_underline", false );
                Qt::Alignment textHAlign =
                        XmlUtil::getAlignmentAttr( node, "align", Qt::AlignHCenter );
                double        textGap =
                        XmlUtil::getDoubleAttr( node, "text_gap", 1.0 );
"""
text = insert_after_in_function(
    text,
    "XmlLabelParser::parseObjectBarcodeNode( const QDomElement &node )",
    '                bool bcChecksumFlag = XmlUtil::getBoolAttr( node, "checksum", true );',
    parser_attrs,
    "parse barcode font properties",
    "        ModelTextObject*",
)

start, end = function_slice(
    text,
    "XmlLabelParser::parseObjectBarcodeNode( const QDomElement &node )",
    "        ModelTextObject*",
)
sub = text[start:end]

if "object->setFontFamily( fontFamily );" not in sub:
    lines = sub.splitlines(keepends=True)

    return_i = None
    for i, line in enumerate(lines):
        if "return new ModelBarcodeObject(" in line:
            return_i = i
            break

    if return_i is None:
        raise RuntimeError("replace barcode parser return: start line not found")

    return_j = None
    for j in range(return_i, min(return_i + 12, len(lines))):
        if ");" in lines[j]:
            return_j = j
            break

    if return_j is None:
        raise RuntimeError("replace barcode parser return: end line not found")

    indent = lines[return_i][:len(lines[return_i]) - len(lines[return_i].lstrip())]

    replacement = [
        f"{indent}auto* object = new ModelBarcodeObject( x0, y0, w, h, lockAspectRatio,\n",
        f"{indent}                                             bcStyle, bcTextFlag, bcChecksumFlag, bcData, bcColorNode,\n",
        f"{indent}                                             QTransform( a[0], a[1], a[2], a[3], a[4], a[5] ) );\n",
        f"{indent}object->setFontFamily( fontFamily );\n",
        f"{indent}object->setFontSize( fontSize );\n",
        f"{indent}object->setFontWeight( fontWeight );\n",
        f"{indent}object->setFontItalicFlag( fontItalicFlag );\n",
        f"{indent}object->setFontUnderlineFlag( fontUnderlineFlag );\n",
        f"{indent}object->setTextHAlign( textHAlign );\n",
        f"{indent}object->setBcTextGap( textGap );\n",
        f"{indent}return object;\n",
    ]

    lines[return_i:return_j + 1] = replacement
    sub = "".join(lines)
    text = text[:start] + sub + text[end:]
    print("[ok] restore barcode font properties after XML load")
else:
    print("[skip] XML restore already present")

write(p, text)

print("Barcode text GUI/font patching completed successfully.")

# Keep the Dutch auto-shrink checkbox readable in a narrow properties panel.
# Only change its translation, not its source string or checkbox behavior.
def shorten_dutch_auto_shrink(root):
    import xml.etree.ElementTree as ET
    from xml.sax.saxutils import escape

    prefix = "sta bij het afdrukken toe dat de tekst kleiner wordt zodat de"
    replacement = "Tekst automatisch verkleinen bij afdrukken"
    translation_pattern = re.compile(r"(<translation\b[^>]*>)(.*?)(</translation>)", re.DOTALL)
    files = sorted((root / "translations").glob("glabels*.ts"))
    updates = []
    already = 0
    for path in files:
        raw = path.read_bytes().decode("utf-8")
        tree = ET.fromstring(raw)
        locale = tree.get("language", "").lower().replace("-", "_")
        if not (locale == "nl" or locale.startswith("nl_") or
                re.search(r"_nl(?:_[a-z]{2})?\.ts$", path.name, re.IGNORECASE)):
            continue
        matches = 0
        def shorten(match):
            nonlocal matches, already
            element = ET.fromstring(match.group(0))
            if len(element):
                return match.group(0)
            current = " ".join((element.text or "").split())
            if current == replacement:
                already += 1
                return match.group(0)
            if (not current.casefold().startswith(prefix) or
                    element.get("type") in ("obsolete", "vanished")):
                return match.group(0)
            matches += 1
            opening = re.sub(r'\s+type\s*=\s*(["\'])unfinished\1', '', match.group(1))
            return opening + escape(replacement) + match.group(3)
        modified = translation_pattern.sub(shorten, raw)
        if matches:
            ET.fromstring(modified)
            updates.append((path, modified, matches))
    if not updates and not already:
        raise RuntimeError("Dutch auto-shrink translation not found; check the upstream Dutch TS file.")
    for path, modified, matches in updates:
        path.write_bytes(modified.encode("utf-8"))
        print(f"[ok] Shortened Dutch auto-shrink checkbox in {path.name} ({matches})")
    if already:
        print("[skip] Short Dutch auto-shrink translation already present")

shorten_dutch_auto_shrink(ROOT)
