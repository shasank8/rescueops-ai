# Each row follows English, Roman Hindi, Hindi, Tamil.
COPY = {
    "short_address": "Address not found with just the house number. Please add the street, a nearby landmark and a six-digit PIN.|Sirf house number se address nahi mila. Street, landmark aur 6 digit PIN bhejein.|सिर्फ मकान नंबर से पता नहीं मिला। गली, नज़दीकी पहचान और छह अंकों का पिन भेजें।|வீட்டு எண்ணை மட்டும் வைத்து முகவரியைக் கண்டறிய முடியவில்லை. தெரு, அடையாளம் மற்றும் ஆறு இலக்க பின்கோடு அனுப்பவும்.",
    "street": "Please add the street or locality.|Street ya area batayein.|गली या इलाका बताएं।|தெரு அல்லது பகுதியைச் சொல்லவும்.",
    "unserved": "We don’t deliver to this PIN. Please share a different delivery address and PIN.|Is PIN par delivery nahi hoti. Doosra address aur PIN bhejein.|इस पिन पर डिलीवरी नहीं होती। दूसरा पता और पिन भेजें।|இந்த பின்கோடில் சேவை இல்லை. வேறு முகவரி மற்றும் பின்கோடு அனுப்பவும்.",
    "unknown_pin": "PIN not found. Please check the six digits and try again.|PIN nahi mila. 6 digit PIN check karein.|पिन नहीं मिला। छह अंक जाँचकर दोबारा भेजें।|பின்கோடு கிடைக்கவில்லை. ஆறு இலக்கங்களைச் சரிபார்க்கவும்.",
    "human": "I’ve passed this chat to the delivery team.|Chat delivery team ko bhej di hai.|यह चैट डिलीवरी टीम को सौंप दी गई है।|இந்த உரையாடல் விநியோகக் குழுவிடம் ஒப்படைக்கப்பட்டது.",
    "slot": "When should we try again? Choose a date and morning, afternoon or evening.|Delivery kis din aur kis waqt karein? Subah, dopahar ya shaam?|डिलीवरी किस दिन और कब करें? सुबह, दोपहर या शाम?|எந்த நாள், எந்த நேரம் வரலாம்? காலை, மதியம் அல்லது மாலை?",
    "miss": "We couldn't reach you.|Aapse baat nahi ho paayi.|आपसे संपर्क नहीं हो पाया।|உங்களைத் தொடர்பு கொள்ள முடியவில்லை.",
    "future": "You requested a later delivery.|Aapne baad mein delivery maangi thi.|आपने बाद में डिलीवरी मांगी थी।|பிறகு வரச் சொன்னீர்கள்.",
    "address_update": "Please share house number, street, landmark and six-digit PIN.|House number, gali, landmark aur 6 digit PIN batayein.|मकान नंबर, गली, लैंडमार्क और छह अंकों का पिन बताएं।|வீட்டு எண், தெரு, அடையாளம் மற்றும் ஆறு இலக்க பின்கோடு தெரிவிக்கவும்.",
    "badpin": "Please check the PIN. We need a serviceable six-digit PIN.|PIN check karein, service wala 6 digit PIN chahiye.|कृपया सेवा क्षेत्र का सही छह अंकों का पिन भेजें।|சேவையில் உள்ள சரியான ஆறு இலக்க பின்கோடை அனுப்பவும்.",
    "prepaid": "Would you like to pay online instead of cash?|Cash ki jagah online pay karna hai?|क्या आप नकद की जगह ऑनलाइन भुगतान करना चाहेंगे?|பணத்திற்குப் பதில் ஆன்லைனில் செலுத்த விருப்பமா?",
    "rto": "Do you want to receive this order or return it?|Order chahiye ya wapas bhejna hai?|ऑर्डर लेना है या वापस भेजना है?|ஆர்டர் வேண்டுமா அல்லது திருப்பி அனுப்பவா?",
    "return": "Return to seller|Seller ko wapas|विक्रेता को वापसी|விற்பனையாளருக்குத் திருப்பி அனுப்புதல்",
    "pay": "Switch to prepaid|Online payment|ऑनलाइन भुगतान|ஆன்லைன் கட்டணம்",
    "confirm": "Please confirm (yes/no).|Confirm karein (haan/nahi).|पुष्टि करें (हाँ/नहीं)।|உறுதி செய்யவும் (ஆம்/இல்லை).",
    "invalid": "Pick today through the next three days, excluding Sunday.|Aaj se 3 din tak, Sunday chhod kar chunein.|आज से अगले तीन दिनों तक, रविवार छोड़कर चुनें।|இன்று முதல் மூன்று நாட்களுக்குள் ஞாயிறு தவிர தேர்வு செய்யவும்.",
    "no_promise": "I can't offer refunds, discounts or free delivery. Retry or return?|Refund, discount ya free delivery nahi de sakte. Delivery ya return?|रिफंड, छूट या मुफ्त डिलीवरी नहीं दे सकते। डिलीवरी या वापसी?|பணத்திருப்பம், தள்ளுபடி அல்லது இலவச விநியோகம் வழங்க இயலாது. மீண்டும் முயலவா அல்லது திருப்பி அனுப்பவா?",
    "close_politely": "Sorry for the trouble. I'll close this chat. Support can help further.|Takleef ke liye maaf karein. Chat band kar raha hoon. Support se baat kar sakte hain.|असुविधा के लिए खेद है। चैट बंद कर रहे हैं। सहायता टीम से संपर्क कर सकते हैं।|சிரமத்திற்கு மன்னிக்கவும். உரையாடலை முடிக்கிறேன். உதவிக் குழுவை அணுகலாம்.",
    "redirect": "I can help with delivery, address, payment or return. Which do you need?|Delivery, address, payment ya return mein kya help chahiye?|डिलीवरी, पता, भुगतान या वापसी में क्या मदद चाहिए?|விநியோகம், முகவரி, கட்டணம் அல்லது திரும்ப அனுப்புதல் எதில் உதவி வேண்டும்?",
    "opt_out": "Opted out. No more messages.|Ab aur messages nahi aayenge.|अब और संदेश नहीं आएंगे।|இனி செய்திகள் வராது.",
    "remind": "Do you still need help with this delivery?|Delivery mein abhi bhi help chahiye?|क्या अभी भी डिलीवरी में मदद चाहिए?|விநியோகத்திற்கு இன்னும் உதவி தேவையா?",
    "reattempt": "Delivery scheduled|Delivery book ho gayi|डिलीवरी तय हो गई|விநியோகம் திட்டமிடப்பட்டது",
    "address": "Address updated.|Address update ho gaya.|पता बदल दिया गया।|முகவரி மாற்றப்பட்டது.",
    "payment-mode": "Switched to prepaid. The courier system sends the link.|Prepaid ho gaya. Link courier system bhejega.|ऑनलाइन भुगतान तय है। लिंक कूरियर सिस्टम भेजेगा।|ஆன்லைன் கட்டணம் தேர்வானது. கூரியர் அமைப்பு இணைப்பை அனுப்பும்.",
    "returned": "Return confirmed.|Return confirm ho gaya.|वापसी तय हो गई।|திரும்ப அனுப்ப உறுதியானது.",
    "morning": "morning|subah|सुबह|காலை",
    "afternoon": "afternoon|dopahar|दोपहर|மதியம்",
    "evening": "evening|shaam|शाम|மாலை",
}


def say(c, key):
    return COPY[key].split("|")[["en", "hinglish", "hi", "ta"].index(c["lang"])]
