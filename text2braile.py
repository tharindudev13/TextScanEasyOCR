from config import BRAILLE_MAP,DIGIT_TO_LETTER

def text_to_braille_cells(input_text):
    braille_stream = []
    in_number_mode = False

    for char in input_text:
        if char.isdigit():
            if not in_number_mode:
                braille_stream.append(('⠼', BRAILLE_MAP['NUM_PREFIX']))
                in_number_mode = True
            letter_equiv = DIGIT_TO_LETTER[char]
            braille_stream.append((char, BRAILLE_MAP[letter_equiv]))
        elif char.isupper():
            in_number_mode = False
            braille_stream.append(('⠠', BRAILLE_MAP['CAP_PREFIX']))
            braille_stream.append((char, BRAILLE_MAP[char.lower()]))
        else:
            in_number_mode = False
            if char in BRAILLE_MAP:
                braille_stream.append((char, BRAILLE_MAP[char]))
            else:
                braille_stream.append((char, BRAILLE_MAP[' ']))
    return braille_stream