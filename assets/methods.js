"use strict";
const query = new URLSearchParams(location.search);
const methodInfo = {
  "Windows Hello for Business": "Your PIN or biometric unlocks a key on your Windows device. The key proves your identity to Entra.",
  "macOS platform credential": "Platform SSO can sign you in to Entra using a key protected by your Mac’s Secure Enclave.",
  "Microsoft Authenticator passkey": "Your phone signs a request bound to the genuine sign-in domain. Select the passkey in Authenticator.",
  "Passkey or FIDO2 security key": "The credential signs a challenge for the domain it belongs to. A FIDO2 record alone leaves the form factor open.",
  "Microsoft Authenticator app registration": "Approval by push, even with number matching, can be relayed. An Authenticator passkey has its own FIDO2 record.",
  "Password": "A copied password can be entered on another site. Try a passkey for a domain-bound sign-in.",
  "Phone verification": "SMS codes and voice approvals can be relayed. A phone registration says nothing about a passkey on that phone.",
  "Software one-time code": "A time-based code can be entered on another site before it expires.",
  "Hardware one-time code": "The token displays a transferable code. A FIDO2 key signs a request bound to the domain.",
  "Recovery email": "This address helps you recover access. It cannot satisfy the phishing-resistant MFA strength.",
  "Temporary Access Pass": "Use this time-limited pass to set up a stronger method. The pass itself is transferable.",
  "Other registration": "We cannot classify this record. Check Security info or ask your administrator."
};
// A generic FIDO2 registration leaves the physical form factor open.
const methodPicture = Object.freeze({
  "Windows Hello for Business":"windows", "macOS platform credential":"mac",
  "Microsoft Authenticator passkey":"phone", "Microsoft Authenticator app registration":"push",
  "Password":"password", "Phone verification":"sms", "Software one-time code":"totp",
  "Hardware one-time code":"oath-token", "Recovery email":"recovery-email",
  "Temporary Access Pass":"tap"
});
const assuranceName = {
  pra: "Phishing-resistant",
  nonPra: "Not phishing-resistant",
  recovery: "Setup or recovery · no PRA",
  unknown: "Unclassified"
};
const headings = {
  broad: "Phishing-resistant MFA",
  keys: "Approved FIDO2 models"
};
