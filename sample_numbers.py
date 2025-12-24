import phonenumbers
from phonenumbers import geocoder, carrier, timezone
from phonenumbers.phonenumberutil import NumberParseException

s = "+31 648237918"  # sample
try:
    pn = phonenumbers.parse(s, None)  # or parse("020 7183 8750", "GB")
except NumberParseException as e:
    print("parse error:", e)
else:
    print("E164:", phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164))
    print("National:", phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.NATIONAL))
    print("International:", phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.INTERNATIONAL))
    print("Valid?:", phonenumbers.is_valid_number(pn))
    print("Possible?:", phonenumbers.is_possible_number(pn))
    print("Region code:", phonenumbers.region_code_for_number(pn))
    print("Number type:", phonenumbers.number_type(pn))  # MOBILE, FIXED_LINE, etc.
    print("Geolocation:", geocoder.description_for_number(pn, "en"))
    print("Carrier:", carrier.name_for_number(pn, "en"))
    print("Timezones:", timezone.time_zones_for_number(pn))