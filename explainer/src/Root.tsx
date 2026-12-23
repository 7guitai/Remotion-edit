import React from 'react';
import {CalculateMetadataFunction, Composition, staticFile, Still} from 'remotion';
import {Episode} from './Episode';
import {Thumbnail, ThumbProps} from './Thumbnail';
import {Timeline} from './types';

type Props = {id: string; tl: Timeline | null};

const calc: CalculateMetadataFunction<Props> = async ({props}) => {
  const res = await fetch(staticFile(`timeline/${props.id}.json`));
  const tl = (await res.json()) as Timeline;
  return {durationInFrames: tl.durationInFrames, fps: tl.fps, width: tl.width, height: tl.height, props: {...props, tl}};
};

export const Root: React.FC = () => (
  <>
    <Still id="Thumb" component={Thumbnail} width={1280} height={720} defaultProps={{lines: ['サムネの{テスト}'], badge: 'AI工作室'} as ThumbProps} />
    <Composition
      id="Episode"
      component={({tl}: Props) => <Episode tl={tl} />}
      durationInFrames={300}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{id: 'ep01', tl: null} as Props}
      calculateMetadata={calc}
    />
  </>
);
