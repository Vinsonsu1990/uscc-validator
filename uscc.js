const CHARSET = '0123456789ABCDEFGHJKLMNPQRTUWXY';
const WEIGHTS = [1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28];

const AUTHORITY = {
  '1': 'Institutional establishment authority (机构编制)',
  '5': 'Civil affairs authority (民政)',
  '9': 'Market regulation authority (工商/市场监管)',
  'Y': 'Other authority (其他)',
  'N': 'Agriculture cooperative authority (农业)',
};

const ENTITY_TYPE = {
  '11': 'Government organ (机关)',
  '12': 'Public institution (事业单位)',
  '13': 'Mass organisation under central establishment control (群众团体)',
  '19': 'Other entity under institutional establishment control (其他)',
  '51': 'Social organisation (社会团体)',
  '52': 'Private non-enterprise unit (民办非企业单位)',
  '53': 'Foundation (基金会)',
  '91': 'Enterprise (企业)',
  '92': 'Individual business / sole trader (个体工商户)',
  '93': "Farmers' professional cooperative (农民专业合作社)",
  N1: "Farmers' professional cooperative (农民专业合作社)",
};

const PROVINCE = {
  11: 'Beijing', 12: 'Tianjin', 13: 'Hebei', 14: 'Shanxi', 15: 'Inner Mongolia',
  21: 'Liaoning', 22: 'Jilin', 23: 'Heilongjiang', 31: 'Shanghai', 32: 'Jiangsu',
  33: 'Zhejiang', 34: 'Anhui', 35: 'Fujian', 36: 'Jiangxi', 37: 'Shandong',
  41: 'Henan', 42: 'Hubei', 43: 'Hunan', 44: 'Guangdong', 45: 'Guangxi',
  46: 'Hainan', 50: 'Chongqing', 51: 'Sichuan', 52: 'Guizhou', 53: 'Yunnan',
  54: 'Tibet', 61: 'Shaanxi', 62: 'Gansu', 63: 'Qinghai', 64: 'Ningxia',
  65: 'Xinjiang', 71: 'Taiwan', 81: 'Hong Kong', 82: 'Macao',
  91: 'Registered outside mainland China',
};

/** Uppercase and strip the spaces, hyphens and full-width brackets people paste. */
function normalize(raw) {
  if (typeof raw !== 'string') throw new TypeError('code must be a string');
  return raw.replace(/[\s\-—()（）]/g, '').toUpperCase();
}

function checkChar(first17) {
  const s = normalize(first17);
  if (s.length !== 17) throw new Error('need exactly 17 characters to compute a check character');
  let total = 0;
  for (let i = 0; i < 17; i++) {
    const v = CHARSET.indexOf(s[i]);
    if (v < 0) throw new Error(`character ${s[i]} is not in the GB 32100 alphabet`);
    total += v * WEIGHTS[i];
  }
  return CHARSET[(31 - (total % 31)) % 31];
}

/** True only if structurally valid *and* the check character matches. */
function validate(raw) {
  let code;
  try {
    code = normalize(raw);
  } catch {
    return false;
  }
  if (code.length !== 18) return false;
  if (!/^[0-9A-HJ-NP-RT-Y]{18}$/.test(code)) return false;
  if (!(code[0] in AUTHORITY)) return false;
  return checkChar(code.slice(0, 17)) === code[17];
}

/**
 * Break a code into its parts without judging whether the entity exists.
 * strict=true throws on a bad check character; the default reports it.
 */
function parse(raw, strict = false) {
  const code = normalize(raw);
  if (code.length !== 18) throw new Error(`expected 18 characters, got ${code.length}`);
  const expected = checkChar(code.slice(0, 17));
  const ok = expected === code[17];
  if (strict && !ok) throw new Error(`check character should be ${expected}, code has ${code[17]}`);

  const entityCode = code.slice(0, 2);
  const region = code.slice(2, 8);
  return {
    code,
    checkChar: expected,
    checkCharValid: ok,
    authorityCode: code[0],
    authority: AUTHORITY[code[0]] || null,
    entityTypeCode: entityCode,
    entityType: ENTITY_TYPE[entityCode] || null,
    regionCode: region,
    province: PROVINCE[Number(region.slice(0, 2))] || null,
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { CHARSET, WEIGHTS, normalize, checkChar, validate, parse };
}
