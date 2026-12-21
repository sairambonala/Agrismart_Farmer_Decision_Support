(() => {
  const copy = {
    en: {radius:"Search radius", customRadius:"Custom distance (km)", invalidRadius:"Enter a radius between 1 and 1,000 km.", locationFound:"Location found", locate:"📍 Use my location", locating:"Requesting your location…", searching:"Searching nearby map data…", denied:"Location permission was denied. Allow location access in your browser settings and try again.", unavailable:"Your device could not determine a location. Move to an open area and try again.", timeout:"Location lookup timed out. Please try again.", unsupported:"Location lookup needs a secure connection (HTTPS or localhost) and a supported browser.", noResults:"No mapped markets or farm shops were found within {radius} km. OpenStreetMap coverage may be incomplete; check e-NAM for mandi listings.", results:"Found {count} nearby places within {radius} km, sorted nearest first.", serviceError:"Nearby map data is temporarily unavailable. Please try again shortly.", distance:"km away", marketplace:"Marketplace", farmShop:"Farm shop", openMap:"Open map and directions ↗", invalid:"The location returned by your browser was invalid."},
    ml: {radius:"തിരയൽ പരിധി", customRadius:"ഇഷ്ടാനുസൃത ദൂരം (കി.മീ.)", invalidRadius:"1 മുതൽ 1,000 കി.മീ. വരെയുള്ള ദൂരം നൽകുക.", locationFound:"സ്ഥലം കണ്ടെത്തി", locate:"📍 എന്റെ സ്ഥലം ഉപയോഗിക്കുക", locating:"നിങ്ങളുടെ സ്ഥലം കണ്ടെത്തുന്നു…", searching:"സമീപത്തെ മാപ്പ് വിവരങ്ങൾ തിരയുന്നു…", denied:"ലൊക്കേഷൻ അനുമതി നിരസിച്ചു. ബ്രൗസർ ക്രമീകരണങ്ങളിൽ അനുമതി നൽകി വീണ്ടും ശ്രമിക്കുക.", unavailable:"നിങ്ങളുടെ ഉപകരണത്തിന് സ്ഥലം കണ്ടെത്താനായില്ല. തുറന്ന സ്ഥലത്ത് നിന്ന് വീണ്ടും ശ്രമിക്കുക.", timeout:"ലൊക്കേഷൻ കണ്ടെത്താൻ സമയം കഴിഞ്ഞു. വീണ്ടും ശ്രമിക്കുക.", unsupported:"ലൊക്കേഷൻ ഉപയോഗിക്കാൻ HTTPS അല്ലെങ്കിൽ localhost ആവശ്യമാണ്.", noResults:"{radius} കിലോമീറ്ററിനുള്ളിൽ മാപ്പിൽ മാർക്കറ്റുകൾ കണ്ടെത്തിയില്ല. OpenStreetMap വിവരങ്ങൾ അപൂർണ്ണമായിരിക്കാം; മണ്ടി വിവരങ്ങൾക്ക് e-NAM പരിശോധിക്കുക.", results:"{radius} കിലോമീറ്ററിനുള്ളിൽ {count} സ്ഥലങ്ങൾ കണ്ടെത്തി. അടുത്തതിൽ നിന്ന് ക്രമപ്പെടുത്തിയിരിക്കുന്നു.", serviceError:"സമീപത്തെ മാപ്പ് വിവരം ഇപ്പോൾ ലഭ്യമല്ല. കുറച്ച് കഴിഞ്ഞ് ശ്രമിക്കുക.", distance:"കി.മീ. അകലെ", marketplace:"മാർക്കറ്റ്", farmShop:"ഫാം ഷോപ്പ്", openMap:"മാപ്പും വഴിയും തുറക്കുക ↗", invalid:"ബ്രൗസർ നൽകിയ ലൊക്കേഷൻ സാധുവല്ല."},
    ta: {radius:"தேடல் தூரம்", customRadius:"தனிப்பயன் தூரம் (கி.மீ.)", invalidRadius:"1 முதல் 1,000 கி.மீ. வரை உள்ளிடவும்.", locationFound:"இடம் கண்டறியப்பட்டது", locate:"📍 எனது இருப்பிடத்தைப் பயன்படுத்து", locating:"உங்கள் இருப்பிடத்தைப் பெறுகிறது…", searching:"அருகிலுள்ள வரைபடத் தகவலைத் தேடுகிறது…", denied:"இருப்பிட அனுமதி மறுக்கப்பட்டது. உலாவி அமைப்புகளில் அனுமதித்து மீண்டும் முயற்சிக்கவும்.", unavailable:"உங்கள் சாதனத்தால் இருப்பிடத்தைக் கண்டறிய முடியவில்லை. திறந்த இடத்தில் மீண்டும் முயற்சிக்கவும்.", timeout:"இருப்பிடக் கோரிக்கை நேரம் முடிந்தது. மீண்டும் முயற்சிக்கவும்.", unsupported:"இருப்பிடத்திற்கு HTTPS அல்லது localhost தேவை.", noResults:"{radius} கி.மீ.க்குள் வரைபடத்தில் சந்தைகள் இல்லை. OpenStreetMap தகவல் முழுமையற்றதாக இருக்கலாம்; மண்டி விவரங்களுக்கு e-NAM பார்க்கவும்.", results:"{radius} கி.மீ.க்குள் {count} இடங்கள் கிடைத்தன; அருகிலிருந்து வரிசைப்படுத்தப்பட்டுள்ளன.", serviceError:"அருகிலுள்ள வரைபடத் தகவல் தற்காலிகமாக கிடைக்கவில்லை. மீண்டும் முயற்சிக்கவும்.", distance:"கி.மீ. தொலைவில்", marketplace:"சந்தை", farmShop:"பண்ணைக் கடை", openMap:"வரைபடம் மற்றும் வழிகளைத் திறக்கவும் ↗", invalid:"உலாவி வழங்கிய இருப்பிடம் தவறானது."},
    te: {radius:"శోధన పరిధి", customRadius:"కస్టమ్ దూరం (కి.మీ.)", invalidRadius:"1 నుండి 100 కి.మీ. మధ్య దూరం నమోదు చేయండి.", locationFound:"లొకేషన్ గుర్తించబడింది", locate:"📍 నా లొకేషన్ ఉపయోగించండి", locating:"మీ లొకేషన్ పొందుతోంది…", searching:"సమీప మ్యాప్ వివరాలను వెతుకుతోంది…", denied:"లొకేషన్ అనుమతి నిరాకరించబడింది. బ్రౌజర్ సెట్టింగుల్లో అనుమతించి మళ్లీ ప్రయత్నించండి.", unavailable:"మీ పరికరం లొకేషన్‌ను గుర్తించలేకపోయింది. బహిరంగ ప్రదేశంలో మళ్లీ ప్రయత్నించండి.", timeout:"లొకేషన్ అభ్యర్థనకు సమయం ముగిసింది. మళ్లీ ప్రయత్నించండి.", unsupported:"లొకేషన్ కోసం HTTPS లేదా localhost అవసరం.", noResults:"{radius} కి.మీ. పరిధిలో మ్యాప్‌లో మార్కెట్లు కనబడలేదు. OpenStreetMap సమాచారం అసంపూర్ణంగా ఉండవచ్చు; మండీ వివరాలకు e-NAM చూడండి.", results:"{radius} కి.మీ. పరిధిలో {count} ప్రదేశాలు దొరికాయి; దగ్గర నుంచి క్రమబద్ధీకరించబడ్డాయి.", serviceError:"సమీప మ్యాప్ వివరాలు తాత్కాలికంగా అందుబాటులో లేవు. కొద్దిసేపటికి మళ్లీ ప్రయత్నించండి.", distance:"కి.మీ. దూరంలో", marketplace:"మార్కెట్", farmShop:"ఫార్మ్ షాప్", openMap:"మ్యాప్ మరియు దిశలు తెరవండి ↗", invalid:"బ్రౌజర్ అందించిన లొకేషన్ సరైంది కాదు."},
    kn: {radius:"ಹುಡುಕಾಟ ವ್ಯಾಪ್ತಿ", customRadius:"ಕಸ್ಟಮ್ ದೂರ (ಕಿ.ಮೀ.)", invalidRadius:"1 ರಿಂದ 1,000 ಕಿ.மೀ. ನಡುವಿನ ದೂರ ನಮೂದಿಸಿ.", locationFound:"ಸ್ಥಳ ಪತ್ತೆಯಾಗಿದೆ", locate:"📍 ನನ್ನ ಸ್ಥಳ ಬಳಸಿ", locating:"ನಿಮ್ಮ ಸ್ಥಳ ಪಡೆಯಲಾಗುತ್ತಿದೆ…", searching:"ಹತ್ತಿರದ ನಕ್ಷೆ ಮಾಹಿತಿಯನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…", denied:"ಸ್ಥಳ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ. ಬ್ರೌಸರ್ ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ಅನುಮತಿಸಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", unavailable:"ನಿಮ್ಮ ಸಾಧನಕ್ಕೆ ಸ್ಥಳವನ್ನು ಕಂಡುಹಿಡಿಯಲಾಗಲಿಲ್ಲ. ತೆರೆದ ಸ್ಥಳದಲ್ಲಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", timeout:"ಸ್ಥಳ ಹುಡುಕಾಟದ ಸಮಯ ಮೀರಿದೆ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", unsupported:"ಸ್ಥಳ ಹುಡುಕಾಟಕ್ಕೆ HTTPS ಅಥವಾ localhost ಅಗತ್ಯ.", noResults:"{radius} ಕಿ.ಮೀ. ಒಳಗೆ ನಕ್ಷೆಯಲ್ಲಿ ಮಾರುಕಟ್ಟೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ. OpenStreetMap ಮಾಹಿತಿ ಅಪೂರ್ಣವಾಗಿರಬಹುದು; ಮಂಡಿ ವಿವರಗಳಿಗೆ e-NAM ನೋಡಿ.", results:"{radius} ಕಿ.ಮೀ. ಒಳಗೆ {count} ಸ್ಥಳಗಳು ಸಿಕ್ಕಿವೆ; ಹತ್ತಿರದಿಂದ ಕ್ರಮಿಸಲಾಗಿದೆ.", serviceError:"ಹತ್ತಿರದ ನಕ್ಷೆ ಮಾಹಿತಿ ತಾತ್ಕಾಲಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ. ಸ್ವಲ್ಪ ಹೊತ್ತಿನ ನಂತರ ಪ್ರಯತ್ನಿಸಿ.", distance:"ಕಿ.ಮೀ. ದೂರ", marketplace:"ಮಾರುಕಟ್ಟೆ", farmShop:"ಫಾರ್ಮ್ ಅಂಗಡಿ", openMap:"ನಕ್ಷೆ ಮತ್ತು ಮಾರ್ಗ ತೆರೆಯಿರಿ ↗", invalid:"ಬ್ರೌಸರ್ ನೀಡಿದ ಸ್ಥಳ ಅಮಾನ್ಯವಾಗಿದೆ."},
    hi: {radius:"खोज की दूरी", customRadius:"कस्टम दूरी (किमी)", invalidRadius:"1 से 1,000 किमी के बीच दूरी दर्ज करें।", locationFound:"लोकेशन मिल गई", locate:"📍 मेरी लोकेशन उपयोग करें", locating:"आपकी लोकेशन ली जा रही है…", searching:"आस-पास के नक्शे पर खोज रहे हैं…", denied:"लोकेशन की अनुमति नहीं मिली। ब्राउज़र सेटिंग में अनुमति देकर फिर कोशिश करें।", unavailable:"डिवाइस लोकेशन नहीं ढूँढ पाया। खुले स्थान से फिर कोशिश करें।", timeout:"लोकेशन अनुरोध का समय समाप्त हुआ। फिर कोशिश करें।", unsupported:"लोकेशन के लिए HTTPS या localhost ज़रूरी है।", noResults:"{radius} किमी के भीतर नक्शे पर बाज़ार नहीं मिले। OpenStreetMap की जानकारी अधूरी हो सकती है; मंडी विवरण के लिए e-NAM देखें।", results:"{radius} किमी के भीतर {count} स्थान मिले; पास से दूर क्रम में।", serviceError:"आस-पास के नक्शे का डेटा अभी उपलब्ध नहीं है। थोड़ी देर बाद कोशिश करें।", distance:"किमी दूर", marketplace:"बाज़ार", farmShop:"फार्म की दुकान", openMap:"नक्शा और रास्ता खोलें ↗", invalid:"ब्राउज़र से मिला स्थान सही नहीं है."}
  };

  const lang = window.marketLanguage || "en";
  const t = copy[lang] || copy.en;
  const button = document.getElementById("locate-markets");
  const radiusSelect = document.getElementById("market-radius");
  const customRadiusField = document.getElementById("custom-radius-field");
  const customRadiusInput = document.getElementById("custom-radius");
  const status = document.getElementById("market-status");
  const locationFound = document.getElementById("market-location-found");
  const results = document.getElementById("market-results");
  const fallback = document.getElementById("market-fallback");
  document.getElementById("radius-label").textContent = t.radius;
  document.getElementById("custom-radius-label").textContent = t.customRadius;
  button.textContent = t.locate;

  function updateCustomRadiusVisibility() {
    customRadiusField.hidden = radiusSelect.value !== "custom";
  }

  function getSelectedRadius() {
    const radius = radiusSelect.value === "custom" ? Number(customRadiusInput.value) : Number(radiusSelect.value);
    if (!Number.isFinite(radius) || radius < 1 || radius > 1000) {
      setStatus(t.invalidRadius, "error");
      if (radiusSelect.value === "custom") customRadiusInput.focus();
      return null;
    }
    return radius;
  }

  function formatRadius(radius) {
    return Number.isInteger(radius) ? String(radius) : String(Number(radius.toFixed(1)));
  }

  function setStatus(message, kind = "") {
    status.textContent = message;
    status.dataset.kind = kind;
  }

  function renderMarkets(markets) {
    results.replaceChildren();
    markets.forEach(market => {
      const card = document.createElement("article");
      card.className = "market-card";
      const title = document.createElement("h2");
      title.textContent = market.name;
      const kind = document.createElement("span");
      kind.className = "market-type";
      kind.textContent = market.kind === "Farm shop" ? t.farmShop : t.marketplace;
      const distance = document.createElement("p");
      distance.textContent = `${market.distance_km} ${t.distance}`;
      const link = document.createElement("a");
      link.href = market.map_url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = t.openMap;
      card.append(title, kind, distance, link);
      results.appendChild(card);
    });
  }

  function renderFallbackMap(url) {
    fallback.replaceChildren();
    if (!url || !url.startsWith("https://www.openstreetmap.org/")) return;
    const link = document.createElement("a");
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Open map at your location ↗";
    fallback.appendChild(link);
  }

  function locationError(error) {
    const message = error.code === 1 ? t.denied : error.code === 3 ? t.timeout : t.unavailable;
    setStatus(message, "error");
    button.disabled = false;
    button.textContent = t.locate;
  }

  async function findMarkets(position, radius) {
    const latitude = position.coords.latitude;
    const longitude = position.coords.longitude;
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
      setStatus(t.invalid, "error");
      button.disabled = false;
      return;
    }
    locationFound.textContent = `${t.locationFound}: ${latitude.toFixed(5)}, ${longitude.toFixed(5)} (±${Math.round(position.coords.accuracy)} m)`;
    locationFound.hidden = false;
    setStatus(t.searching);
    try {
      const response = await fetch("/api/nearby-markets", {
        method: "POST",
        headers: {"Content-Type": "application/json", "X-CSRFToken": document.querySelector("meta[name=csrf-token]").content},
      body: JSON.stringify({latitude, longitude, radius_km: radius})
      });
      const data = await response.json();
      if (!response.ok) {
        renderFallbackMap(data.map_url);
        throw new Error(data.error || t.serviceError);
      }
      renderMarkets(data.markets || []);
      const radiusLabel = formatRadius(data.radius_km);
      if (!data.count) {
        setStatus(t.noResults.replace("{radius}", radiusLabel), "error");
      } else {
        setStatus(t.results.replace("{count}", String(data.count)).replace("{radius}", radiusLabel), "success");
      }
    } catch (error) {
      setStatus(error.message || t.serviceError, "error");
    } finally {
      button.disabled = false;
      button.textContent = t.locate;
    }
  }

  button.addEventListener("click", () => {
    results.replaceChildren();
    fallback.replaceChildren();
    locationFound.hidden = true;
    const radius = getSelectedRadius();
    if (radius === null) return;
    if (!window.isSecureContext || !navigator.geolocation) {
      setStatus(t.unsupported, "error");
      return;
    }
    button.disabled = true;
    button.textContent = t.locating;
    setStatus(t.locating);
    navigator.geolocation.getCurrentPosition(position => findMarkets(position, radius), locationError, {
      enableHighAccuracy: true,
      timeout: 20000,
      maximumAge: 0
    });
  });

  radiusSelect.addEventListener("change", updateCustomRadiusVisibility);
  customRadiusInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      button.click();
    }
  });
  updateCustomRadiusVisibility();
})();
