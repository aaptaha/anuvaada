# Translation style

English (`en_IN`) is the canonical text. Hindi (`hi_IN`) is translated from it,
by the maintainer or with their review, and is the source for any other Indian
language (Gujarati, Kannada, Bengali, Telugu, ...), which keeps its style and
checks its meaning against the English. This style (everyday words of the
language, no loanwords) is the maintainer's choice for every Indian language,
southern ones included. These rules are the maintainer's, with Hindi as the
worked example.

The first Gujarati and Kannada translations followed an older, tatsam-first
version of these rules, and a Kannada reader said they read like talking to
a scholar. In December 2026 the maintainer moved all three languages to the
everyday register below.

## Rules for every Indian language

1. **Everyday words, not loanwords and not bookish ones.** Write the way a
   native speaker talks on a server: the language's own everyday words
   first (Hindi काम, फिर से, पहले, देखो; Kannada ಮತ್ತೆ, ಯಾಕೆ, ಪುಕ್ಸಟ್ಟೆ;
   Gujarati ફરીથી, કેમ, કામ), and tatsam words where they are the usual ones
   (सन्देश, कारण, अधिकार, आदेश). Don't use loanwords (English, Persian,
   Arabic, ...), except the platform's own terms below, and old loans that
   are simply the language's everyday word with no native one in common
   use (Hindi बस, शायद; Gujarati પસન્દ, ખાલી, શરત; Kannada ಖಾಲಿ, ಮಾಹಿತಿ,
   ಷರತ್ತು). Don't use coined or bookish words a reader would stop at
   (no longer used: उपाभिधान, सार्वकेत, पूर्वन्यस्त, निम्नलिखित, पुनः, कार्य for काम).
   When the native word in one language is a loan or bookish in another,
   each language takes its own everyday word, but a term is kept the same
   across languages wherever it is natural in each (भूमिका, आदेश, परिचयाङ्क,
   पूर्वनिर्धारित, तर्क).
   - Hindi examples: input निवेश, parsing विश्लेषण, data दत्तांश, log अभिलेख,
     enroll नामाङ्कन, shoo/expel निष्कासित, URL कड़ी, "जिससे" instead of
     "ताकि", "के समय" instead of "के दौरान", "कष्ट देना" instead of "परेशान करना".
   - Loanwords kept in Hindi only because the language has no word for them
     (names, and the platform's own terms): चैनल, डिस्कॉर्ड, बॉट, ऍम्बॅड, मिनट,
     मार्कडाउन, and API (in Latin letters, in every language).
   - **Words that are command names stay,** even where an everyday word
     exists, so that the text matches the command: तर्क (debate), विन्यास
     (configure), सङ्घ (server), सहायता.
   - **Words chosen for a reference or a joke stay,** however formal they
     look, and carry over to every language: द्यूत in "Please bet some
     money" (the Mahabharata dice game, for the chausar GIF in betroll),
     सेवाभृत् सङ्घ for "Servers serving", the mock-formal अनौपाधिक क्षमा.
     Before replacing a formal word, read the code around the message, and
     ask the maintainer if the word might be deliberate. Plain snark still
     takes the everyday word (कङ्गाल, not दरिद्रावस्था).

   **Sentences** are short and plain, in standard grammar. Snarky messages
   may use spoken forms (Kannada ಯಾಕೆ, ಅನ್ತ, ಕಿತ್ಕೊಳ್ತಿದ್ದೀಯ; Gujarati ને for
   અને).

2. **Nasals: अनुस्वारस्य ययि परसवर्णः.** Before a stop or a nasal, write the
   nasal of that consonant's class, not the anusvara:
   - before क ख ग घ ङ: ङ् (सङ्घ, सङ्ख्या, अङ्क)
   - before च छ ज झ ञ: ञ् (पञ्च, सञ्चिका, व्यञ्जन)
   - before ट ठ ड ढ ण: ण् (घण्टा, सॅकण्ड)
   - before त थ द ध न: न् (सन्देश, अन्दर, प्रबन्ध, स्वतन्त्रता)
   - before प फ ब भ म: म् (आरम्भ, सम्भव, सम्बन्ध)

   The anusvara stays before श ष स ह य र ल व (दत्तांश, संवाद, संसार) and at
   the end of a word. A nasal *vowel* is not covered by the rule: write it with
   the chandrabindu (हाँ, कहाँ, जाएँगे, माँगो), or with the anusvara only where
   a vowel sign above the letter leaves no room (में, हैं, करेंगे, क्योंकि).

   The same holds in every Indic script that has an anusvara (Bengali,
   Gurmukhi, Gujarati, Odia, Telugu, Kannada, Malayalam), with each script's
   own class nasals; `po.py check` checks all of them. Follow the script's own
   conventions where they differ (like Gurmukhi's tippi and bindi, or the
   word-final anusvara of Malayalam, Telugu and Kannada, which is fine).

3. **Numerals.** Use the script's own digits in running text (Hindi: ₹२०,
   ३० सॅकण्ड, ५ मिनट), never inside placeholders, code or backticks.

4. **Keep the structure exactly.** Placeholders (`{member}`), backticks, markdown
   (`**`, `__`, `~~`, `||`), emoji, links and line breaks must stay; the code
   formats and decorates the text after translating it. A placeholder that is
   renamed or dropped crashes the command (`.format()` raises an error), so
   `po.py check` treats it as an error.

5. **Register.** Match the English: snarky messages use the informal "you"
   (Hindi तुम), polite ones the respectful one (Hindi आप). The bot speaks of
   itself in the masculine first person (Hindi "भेजूँगा", "नही कर सकता").
   Map by politeness, not by form: Hindi आप is everyday polite, which is
   Gujarati તમે and Kannada ನೀವು (not Gujarati આપ or Kannada ತಾವು, which
   are a step more formal); Hindi तुम is Gujarati તું and Kannada ನೀನು.

6. **Command names.** Write the language's own slash command and aliases
   where they exist (Hindi `/आ विन्यास`, `/आ पुनरादान`, `/आ प्रातः`,
   `/आ बोलो`), otherwise the English ones (`/aa config`).

7. **Fragments.** Some strings are pieces of a sentence. Footers are built as
   "{name} द्वारा {footer_action}।", so a footer action is a participle
   (तर्क प्रस्तावित, प्रयत्न किया गया). Button labels stay short.

8. **Work from full texts, not msgids.** A msgid can be a short key ("Pick
   the anyboard channel, in 20s." stands for three sentences). Take the
   style from the Hindi translation and the meaning from the full English in
   the `en_IN` .po; when they disagree, the English wins, unless the Hindi
   adapts it on purpose.

## Hindi (hi_IN)

House spellings, by how the existing files write them: उपयोक्ता, सॅकण्ड,
अन्दर, सन्देश. Both नहीं and नही are fine.

| English | Hindi |
|---|---|
| server | सङ्घ |
| server manager | सङ्घ प्रबन्धक |
| channel | चैनल |
| role | भूमिका (mute role: मूक भूमिका) |
| member / user | सदस्य / उपयोक्ता |
| moderator, to moderate | नियामक, नियमन करना |
| admin | प्रशासक |
| permission | अधिकार (allowing something: अनुमति) |
| whitelist / blacklist | अनुमति देना / अनुमति हटाना (allowed channels: अनुमत चैनल) |
| command | आदेश |
| category / alias | श्रेणी / उपनाम |
| leaderboard | क्रमसूची |
| banner | पताका |
| database / data | दत्तांशनिधि / दत्तांश (both masculine: "का कोई दत्तांशनिधि", "हटा दिया गया") |
| file / URL, link | सञ्चिका / कड़ी |
| ID (Discord's numeric IDs) | परिचयाङ्क (परिचय as in परिचय-पत्र, अङ्क as in दिनाङ्क) |
| default | पूर्वनिर्धारित ("पूर्वनिर्धारित: ० दिन।"); a default emoji is सामान्य |
| embed | ऍम्बॅड |
| reaction, to react | प्रतिक्रिया, प्रतिक्रिया देना |
| mention | उल्लेख |
| error | त्रुटि |
| configuration | विन्यास |
| debate / topic / participant | तर्क / विषय / प्रतिभागी |
| enabled / disabled | सक्षम / अक्षम |
| promote (in role hierarchy) | पदोन्नति (hierarchy: पदानुक्रम) |
| meta server | विचारस्थल ("कृपया विचारस्थल में सूचित करें!") |
| Okay / Done / Yes / No | ठीक है / हो गया / हाँ / नही |
| Slomo | अर्रे कछुए |
| dimwit / stupid / bruh | मन्दबुद्धि / मूर्ख / भाई |
| deletboard / anyboard | विलुप्तपट्ट / कुछपट्ट |

## Other languages

Add a section for each language when it is first translated, with its house
spellings and a glossary like the one above, built from the Hindi choices
where they carry over naturally. Later translations then stay consistent.

## Gujarati (gu_IN)

Not yet reviewed by a native reader: the first translation (December 2026)
was made from the Hindi, then reworked into the everyday register.

- **Register:** તમે for आप, તું for तुम and तू (the snarky messages).
  Gujarati આપ is a step more formal than Hindi आप, so it isn't used.
- **Punctuation:** the full stop `.`, not the danda.
- **Postpositions** attach to placeholders: `{member}ને`, `{guild}ની`,
  `{author}એ`.
- **Nasals:** class nasals as in the rules (સઙ્ઘ, સઞ્ચિકા, સન્દેશ,
  સૅકણ્ડ, પ્રબન્ધ, આરમ્ભ, આઙ્કડા). Gujarati writes nasal vowels with the
  anusvara, which stays at the end of a word (માં, છું, હતાં) and under a
  vowel sign above the letter (પહોંચ, ફેંકાયો). After a bare consonant or
  ા િ ુ ૂ, before a stop or nasal, `po.py check` can't tell it from a nasal
  letter, so such words are rephrased (પહેલાં જેવું for પહેલાંની જેમ, આ પૈકી
  for આમાંથી; no માંથી,
  વાંચવું, ચૂંટવું, ટૂંકું), or, where there is no other word, written with
  the chandrabindu (કાઁટો).
- **Commands:** the Gujarati slash command is `/આ` (prefix `આ.`), and
  every command has Gujarati aliases next to its Hindi ones, so write those
  (`/આ પ્રાતઃ`, `/આ વિન્યાસ`, `/આ પુનરાદાન`, `/આ બોલો`, `/આ પરિચય`, `સઙ્ઘ`,
  `ઇમોજી_ઉમેરો`, `સ્વાગત`, `નિર્મૂક`). Gujarati help is `/આ સહાયતા`, since
  there is no `/સહાયતા`. Flags and words the commands accept: `--સ્થિર`,
  `--ગતિમાન`, `--વર્ણન`, `--પાદલેખ`, `--સહાયતા`, `--પ્રત્યાદેશ`, `નિકાસ`,
  `આયાત`, `છાપ`, `કાંટો`/`કાઁટો` (the English ones work in every language).
- **Slash command and option names** can't be Gujarati words with vowel
  signs, virama or visarga: Discord allows those of Devanagari and Thai,
  but not Gujarati ones, so `/આપ્તઃ`, `/સહાયતા` and Gujarati option names
  would fail to register. The options (`cmd`, `file`, `file_2`, `for_what`)
  stay untranslated.
- **Loanwords kept:** ચૅનલ (feminine), ડિસ્કૉર્ડ, બૉટ, ઍમ્બૅડ, ઇમોજી
  (neuter), મિનિટ, કલાક (hour, no native word), માર્કડાઉન, જિલ્લો.
- **Adaptations** carried over from the Hindi, for Gujarat: gujia ઘૂઘરો,
  Haldiram vs Bikanervala બાલાજી vs ગોપાલ, छाँछ છાશ; Paytm stays. Doga
  ("I'm not Doga") became Sardar Patel uniting the princely states.
  Slogans aren't translated as they are (the maintainer's rule): the Hindi's
  Amul jingle became the Amul parlours in Gujarat's gardens (ગાર્ડન). If a
  slogan is ever kept, it says India, not Bharat.

| English | Gujarati |
|---|---|
| server | સઙ્ઘ |
| server manager | સઙ્ઘ પ્રબન્ધક |
| channel | ચૅનલ |
| role | ભૂમિકા (mute role: મૂક ભૂમિકા) |
| member / user | સદસ્ય / વપરાશકર્તા |
| moderator, to moderate | નિયામક, નિયમન કરવું |
| admin | પ્રશાસક |
| permission | અધિકાર (allowing something: અનુમતિ) |
| whitelist / blacklist | અનુમતિ આપવી / અનુમતિ હટાવવી (allowed channels: અનુમત ચૅનલ) |
| command | આદેશ |
| category / alias | શ્રેણી / ઉપનામ |
| leaderboard | ક્રમસૂચિ |
| database / data / statistics | દત્તાંશનિધિ (masculine) / દત્તાંશ / આઙ્કડા |
| file / URL, link | સઞ્ચિકા / કડી |
| ID | પરિચયાઙ્ક |
| default | પૂર્વનિર્ધારિત; a default emoji is સામાન્ય |
| embed | ઍમ્બૅડ |
| emoji, to add, custom | ઇમોજી, ઉમેરવું, (સઙ્ઘનાં) પોતાનાં ઇમોજી |
| to delete | હટાવવું |
| reaction, to react | પ્રતિક્રિયા, પ્રતિક્રિયા આપવી |
| mention | ઉલ્લેખ |
| error | ત્રુટિ |
| configuration | વિન્યાસ |
| to pick | પસન્દ કરવું |
| debate / topic / participant | તર્ક / વિષય / પ્રતિભાગી |
| enabled / disabled | સક્ષમ / અક્ષમ |
| promote (in role hierarchy) | પદોન્નતિ (hierarchy: પદાનુક્રમ) |
| mute / unmute | ચૂપ કરવું / નિર્મૂક કરવું |
| ban / kick | પ્રતિબન્ધ મૂકવો / કાઢવું |
| banner | પતાકા |
| meta server | વિચારસ્થળ |
| second / minute / hour | સૅકણ્ડ / મિનિટ / કલાક |
| Okay / Done / Yes / No | ઠીક છે / થઈ ગયું / હા / ના |
| Slomo | અરે કાચબા |
| dimwit / stupid / bruh | મન્દબુદ્ધિ / મૂર્ખ / ભાઈ |
| deletboard / anyboard | વિલુપ્તપટ્ટ / કંઈપટ્ટ |

## Kannada (kn_IN)

Not yet reviewed by a native reader: the first translation (December 2026)
was made from the Hindi, then reworked into the everyday register.

- **Register:** ನೀವು for आप, ನೀನು for तुम and तू (the snarky messages, with
  imperatives like ಕೊಡು, ಮಾಡು). Kannada verbs aren't gendered in the first
  and second person, so the bot's masculine voice rarely shows.
- **Punctuation:** the full stop `.`, not the danda.
- **People in placeholders** take ಅವರು and its cases, since a suffix can't
  follow an unknown name: `{member} ಅವರಿಗೆ`, `{author} ಅವರು`, `{user} ಅವರ`.
  Servers and channels take their noun: `{guild} ಸಙ್ಘದಿನ್ದ`,
  `{channel} ಚಾನೆಲಿನಲ್ಲಿ`. Loanwords ending in a consonant are declined with
  ಇ/ಉ (ಚಾನೆಲಿನ, ಬಾಟುಗಳು, ಎಮ್ಬೆಡಿನಲ್ಲಿ), not with a zero-width non-joiner.
- **Nasals:** Kannada has no nasal vowels, so the anusvara never stands
  before a stop or nasal: always the class nasal, in native words too (ಒನ್ದು,
  ಎನ್ದು, ಹಿನ್ದೆ, ಮುನ್ದೆ, ತುಮ್ಬಾ, ಗಣ್ಟೆ, ಸೆಕೆಣ್ಡು, ದಿನ್ದ, ಗಿನ್ತ, ಆಙ್ಗ್ಲ). It stays
  before ಯ ರ ಲ ವ ಶ ಷ ಸ ಹ (ದತ್ತಾಂಶ, ಫಲಿತಾಂಶ, ಸಂಸ್ಕರಿಸು) and at the end of a word.
- **Commands:** the Kannada slash command is `/ಆ` (prefix `ಆ.`), and every
  command has Kannada aliases, so write those (`/ಆ ಪ್ರಾತಃ`, `/ಆ ವಿನ್ಯಾಸ`,
  `/ಆ ಪುನರಾದಾನ`, `/ಆ ಹೇಳು`, `/ಆ ಪರಿಚಯ`, `ಸಙ್ಘ`, `ಎಮೋಜಿ_ಸೇರಿಸು`, `ಸ್ವಾಗತ`,
  `ನಿರ್ಮೂಕ`, `ಕೊಡು`, `ತೆಗೆದುಕೊ`). Kannada help is `/ಆ ಸಹಾಯ`: like Gujarati,
  Discord rejects Kannada vowel signs in names, so there is no `/ಆಪ್ತಃ` or
  `/ಸಹಾಯ`, and the slash options stay untranslated. Flags and words the
  commands accept: `--ಸ್ಥಿರ`, `--ಚಲಿತ`, `--ವಿವರಣೆ`, `--ಅಡಿಬರಹ`, `--ಸಹಾಯ`,
  `--ಪ್ರತ್ಯಾದೇಶ`, `ನಿರ್ಯಾತ`, `ಆಯಾತ`, `ಹೊರತು`, `ತಲೆ`, `ಬಾಲ`.
- **Native words over loans,** where Kannada has them: ಕೀಲಿ (key), ಗುಣ್ಡಿ
  (button), ಪಣ (wager), ಸೀಸೆ (bottle), ಮುಟ್ಟುಗೋಲು (confiscation), ನಿರ್ಬನ್ಧ
  (restriction), ಹಿನ್ನೆಲೆ (background), ಅಡಿಬರಹ (footer), ಕಡತ (file; ಸಞ್ಚಿಕೆ
  is a magazine issue in Kannada), ಕೊಣ್ಡಿ (link), ಬಳಕೆದಾರ (user), ಪುಕ್ಸಟ್ಟೆ
  (free, the colloquial ಪುಕ್ಕಟೆ), ದಿವಾಳಿ (broke, for Hindi कङ्गाल: Kannada
  ಕಙ್ಗಾಲು means panicked or helpless).
- **Adaptations** carried over from the Hindi, for Karnataka: gujia
  ಕರ್ಜಿಕಾಯಿ, Haldiram vs Bikanervala MTR vs Vidyarthi Bhavan, छाँछ ಮಜ್ಜಿಗೆ;
  Paytm stays, and Doga became Rocky Bhai (KGF). Bruh is ಗುರು. Slogans aren't translated as they are:
  the Hindi's Amul jingle became the morning milk run to the Nandini stall.

| English | Kannada |
|---|---|
| server | ಸಙ್ಘ |
| server manager | ಸಙ್ಘ ಪ್ರಬನ್ಧಕ |
| channel | ಚಾನೆಲ್ |
| role | ಭೂಮಿಕೆ (mute role: ಮೂಕ ಭೂಮಿಕೆ) |
| member / user | ಸದಸ್ಯ / ಬಳಕೆದಾರ |
| moderator, to moderate | ನಿಯಾಮಕ, ನಿಯಮನ ಮಾಡು |
| admin | ಪ್ರಶಾಸಕ |
| permission | ಅಧಿಕಾರ (allowing something: ಅನುಮತಿ) |
| whitelist / blacklist | ಅನುಮತಿ ಕೊಡು / ಅನುಮತಿ ತೆಗೆ (allowed channels: ಅನುಮತ ಚಾನೆಲುಗಳು) |
| command | ಆದೇಶ |
| category / alias | ಶ್ರೇಣಿ / ಉಪನಾಮ |
| leaderboard | ಕ್ರಮಸೂಚಿ |
| database / data / statistics | ದತ್ತಾಂಶನಿಧಿ / ದತ್ತಾಂಶ / ಅಙ್ಕಿಅಂಶ |
| file / URL, link | ಕಡತ / ಕೊಣ್ಡಿ |
| ID | ಪರಿಚಯಾಙ್ಕ |
| default | ಪೂರ್ವನಿರ್ಧಾರಿತ; a default emoji is ಸಾಮಾನ್ಯ |
| embed | ಎಮ್ಬೆಡ್ |
| emoji, to add, custom | ಎಮೋಜಿ, ಸೇರಿಸು, (ಸಙ್ಘದ) ಸ್ವನ್ತ ಎಮೋಜಿ (ಅನುಕೂಲಿತ reads as "made convenient") |
| to delete | ಅಳಿಸು |
| reaction, to react | ಪ್ರತಿಕ್ರಿಯೆ, ಪ್ರತಿಕ್ರಿಯಿಸು |
| mention | ಉಲ್ಲೇಖ, ಉಲ್ಲೇಖಿಸು |
| error | ದೋಷ |
| configuration | ವಿನ್ಯಾಸ |
| to pick | ಆಯ್ಕೆಮಾಡು |
| debate / topic / participant | ತರ್ಕ / ವಿಷಯ / ಪ್ರತಿಭಾಗಿ |
| enabled / disabled | ಸಕ್ಷಮ / ಅಕ್ಷಮ |
| promote (in role hierarchy) | ಪದೋನ್ನತಿ (hierarchy: ಪದಾನುಕ್ರಮ) |
| mute / unmute | ಮೂಕಗೊಳಿಸು / ನಿರ್ಮೂಕಗೊಳಿಸು |
| ban / unban / kick | ನಿಷೇಧಿಸು / ನಿಷೇಧ ತೆರವು / ಹೊರಹಾಕು |
| banner | ಪತಾಕೆ |
| meta server | ವಿಚಾರಸ್ಥಳ |
| second / minute / hour | ಸೆಕೆಣ್ಡು / ನಿಮಿಷ / ಗಣ್ಟೆ |
| Okay / Done / Yes / No | ಸರಿ / ಆಯಿತು / ಹೌದು / ಇಲ್ಲ |
| Slomo | ಏ ಆಮೆ |
| dimwit / stupid / bruh | ಮನ್ದಬುದ್ಧಿ / ಮೂರ್ಖ / ಗುರು |
| deletboard / anyboard | ವಿಲುಪ್ತಫಲಕ / ಯಾವುದೇಫಲಕ |
