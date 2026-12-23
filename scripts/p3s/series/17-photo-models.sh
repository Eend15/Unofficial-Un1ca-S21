# UN1CA unica/patches/saiv, vendor part  (ADAPTED). Step 6 puts the files in the vendor image.
# Only real TFLite models: the donor's other ones (ENNC/NNC files, many of them also named .tflite) are compiled for its own NPU.
# The donor's /system/saiv stays: the donor's gallery and text recognition read it. The phone's midas_config.json stays too: it already lists p3s.
mkdir -p "$W/vendor-edit"; : > "$W/vendor-edit/add"; : > "$W/vendor-edit/remove"
model() { [ "$(head -c 8 "$DONOR/vendor/$1" | tail -c 4)" = TFL3 ] && [ ! -e "$TGT/vendor/$1" ] || { echo "not a new TFLite model: $1"; exit 1; }; echo "$1" >> "$W/vendor-edit/add"; }
M=etc/midas; H=etc/saiv/image_understanding/db/hs_segmenter
# picture score, face score and moire detection: named in the phone's own midas_config.json, but the files were missing
for f in $M/SRIBMQA_aiIQA_V100_FP32.tflite $M/SRIBMQA_aiFiQA_V100_FP32.tflite $M/moire_detection/moire_detection.tflite; do grep -qF "\"${f#$M/}\"" "$TGT/vendor/$M/midas_config.json"; model $f; done
# Photo Editor: people and background suggestions of the object eraser (GPU and CPU models)
for f in 12-23_PhotoEditor_SuggestErases_HumanSeg:v1.10.0_HumanSeg 12-39_PhotoEditor_SuggestErases_BGPclassifier:v1.10.1_BGPclassifier; do
    i=$H/${f%:*}.info; m=$H/${f%%SuggestErases*}SuggestErases_${f#*:}.tflite; model $m; grep -qF "/vendor/$m" "$DONOR/vendor/$i"; echo "$i" >> "$W/vendor-edit/add"; done
# The phone's image tagger V701 model: the donor's gallery has V1101 and does not read it. UN1CA removes it too; it makes the room for the files above.
echo saiv/image_understanding/db/aig_classifier/aig_classifier_cnn.tflite > "$W/vendor-edit/remove"
# No face restoration model exists for this chip; stock does not offer it either
F=$SYS/etc/floating_feature.xml; [ "$(grep -c ',FACERESTORATION</SEC_FLOATING_FEATURE_SAIV_CONFIG_MIDAS>' "$F")" = 1 ]
sed 's#,FACERESTORATION</SEC_FLOATING_FEATURE_SAIV_CONFIG_MIDAS>#</SEC_FLOATING_FEATURE_SAIV_CONFIG_MIDAS>#' "$F" > "$W/t"; rm "$F"; mv "$W/t" "$F"; chmod 644 "$F"
