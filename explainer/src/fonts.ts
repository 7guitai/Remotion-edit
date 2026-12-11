import {continueRender, delayRender, staticFile} from 'remotion';

let loaded = false;

export const ensureFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('fonts');
  const faces = [
    new FontFace('MPRounded', `url(${staticFile('fonts/MPLUSRounded1c-Black.ttf')})`, {weight: '900'}),
    new FontFace('MPRounded', `url(${staticFile('fonts/MPLUSRounded1c-ExtraBold.ttf')})`, {weight: '800'}),
    new FontFace('MPRounded', `url(${staticFile('fonts/MPLUSRounded1c-Bold.ttf')})`, {weight: '700'}),
    new FontFace('Dela', `url(${staticFile('fonts/DelaGothicOne-Regular.ttf')})`, {weight: '400'}),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((fs) => {
      fs.forEach((f) => document.fonts.add(f));
      continueRender(handle);
    })
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};
