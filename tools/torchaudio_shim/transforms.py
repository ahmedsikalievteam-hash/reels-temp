import math, torch, torch.nn as nn
def _hz2mel(f, scale):
    if scale=="htk": return 2595.0*math.log10(1.0+f/700.0)
    fs=200/3; m=f/fs; mh=1000/fs; ls=math.log(6.4)/27
    return mh+math.log(f/1000)/ls if f>=1000 else m
def _mel2hz(m, scale):
    if scale=="htk": return 700.0*(10**(m/2595.0)-1.0)
    fs=200/3; mh=1000/fs; ls=math.log(6.4)/27
    return torch.where(m>=mh, 1000*torch.exp(ls*(m-mh)), fs*m)
def fbanks(n_freqs,f_min,f_max,n_mels,sr,norm,scale):
    all_f=torch.linspace(0,sr//2,n_freqs)
    mp=torch.linspace(_hz2mel(f_min,scale),_hz2mel(f_max,scale),n_mels+2)
    fp=_mel2hz(mp,scale) if scale!="htk" else 700.0*(10**(mp/2595.0)-1.0)
    fd=fp[1:]-fp[:-1]; sl=fp.unsqueeze(0)-all_f.unsqueeze(1)
    down=(-1.0*sl[:,:-2])/fd[:-1]; up=sl[:,2:]/fd[1:]
    fb=torch.clamp(torch.min(down,up),min=0)
    if norm=="slaney":
        en=2.0/(fp[2:n_mels+2]-fp[:n_mels]); fb*=en.unsqueeze(0)
    return fb
class MelSpectrogram(nn.Module):
    def __init__(self,sample_rate=16000,n_fft=400,win_length=None,hop_length=None,f_min=0.0,f_max=None,n_mels=128,center=True,norm=None,mel_scale="htk",power=2.0,**k):
        super().__init__()
        self.n_fft=n_fft; self.win=win_length or n_fft; self.hop=hop_length or self.win//2; self.center=center; self.power=power
        self.spectrogram=nn.Module(); self.mel_scale=nn.Module()
        self.spectrogram.register_buffer("window",torch.hann_window(self.win))
        self.mel_scale.register_buffer("fb",fbanks(n_fft//2+1,f_min,f_max or sample_rate/2,n_mels,sample_rate,norm,mel_scale))
    def forward(self,x):
        sh=x.shape; x=x.reshape(-1,sh[-1])
        s=torch.stft(x,self.n_fft,self.hop,self.win,self.spectrogram.window,center=self.center,pad_mode="reflect",return_complex=True).abs()**self.power
        m=torch.matmul(s.transpose(-1,-2),self.mel_scale.fb).transpose(-1,-2)
        return m.reshape(sh[:-1]+m.shape[-2:])
