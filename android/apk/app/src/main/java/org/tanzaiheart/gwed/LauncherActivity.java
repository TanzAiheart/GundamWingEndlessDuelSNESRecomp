package org.tanzaiheart.gwed;
import android.app.Activity;
import android.content.Intent;
import android.content.res.AssetManager;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.*;
import java.security.MessageDigest;

public final class LauncherActivity extends Activity {
  private static final int PICK=41, SIZE=2097152;
  private static final String HASH="dd94308d822636c6ddf73c5e2644c84f2eb8fb4d9201150fc5f37d44d6f423f1";
  private TextView status;
  private Button play, pick;
  private File rom;
  @Override public void onCreate(Bundle b) {
    super.onCreate(b);
    rom=new File(getFilesDir(),"gwed.sfc");
    LinearLayout layout=new LinearLayout(this);
    layout.setOrientation(LinearLayout.VERTICAL);
    layout.setPadding(32,32,32,32);
    status=new TextView(this);
    status.setText("Gundam Wing Endless Duel — experimental ARM64 build");
    pick=new Button(this); pick.setText("Import original Japanese ROM");
    play=new Button(this); play.setText("Play (physical controller required)");
    layout.addView(status); layout.addView(pick); layout.addView(play);
    setContentView(layout);
    pick.setOnClickListener(v->{
      Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);
      i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("*/*");
      startActivityForResult(i,PICK);
    });
    play.setOnClickListener(v->{
      play.setEnabled(false); pick.setEnabled(false);
      new Thread(()->{
        try {
          if(!valid(rom)) throw new IOException("Import the correct ROM first");
          copyAssets("mods/preloaded/packages",new File(getFilesDir(),"mods/preloaded/packages"));
          runOnUiThread(()->{refresh(); startActivity(new Intent(this,GameActivity.class));});
        } catch(Exception e){runOnUiThread(()->{refresh();status.setText(e.getMessage());});}
      }).start();
    });
    refresh();
  }
  private static boolean valid(File f) {
    try {
      if(f.length()!=SIZE)return false;
      MessageDigest md=MessageDigest.getInstance("SHA-256");
      try(InputStream in=new FileInputStream(f)){byte[] b=new byte[8192]; int n; while((n=in.read(b))!=-1)md.update(b,0,n);}
      StringBuilder s=new StringBuilder(); for(byte x:md.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",x&255));
      return HASH.equals(s.toString());
    } catch(Exception e){return false;}
  }
  private void refresh(){
    boolean ok=valid(rom);
    status.setText(ok?"Original ROM verified.":"Import the original 2 MiB Japanese .sfc ROM (extract ZIP first).");
    play.setEnabled(ok);pick.setEnabled(true);
  }
  @Override protected void onActivityResult(int req,int result,Intent data){
    super.onActivityResult(req,result,data);
    if(req!=PICK||result!=RESULT_OK||data==null||data.getData()==null)return;
    pick.setEnabled(false);play.setEnabled(false);
    new Thread(()->{
      File temp=new File(getFilesDir(),"gwed.import");
      try {
        try(InputStream in=getContentResolver().openInputStream(data.getData()); OutputStream out=new FileOutputStream(temp)){
          if(in==null)throw new IOException("Unable to open file");
          byte[] b=new byte[8192];int n,total=0;
          while((n=in.read(b))!=-1){total+=n;if(total>SIZE)throw new IOException("Wrong ROM size");out.write(b,0,n);}
        }
        if(!valid(temp))throw new IOException("ROM SHA-256 mismatch");
        if(!temp.renameTo(rom))throw new IOException("Unable to save ROM");
        runOnUiThread(this::refresh);
      }catch(Exception e){temp.delete();runOnUiThread(()->{refresh();status.setText(e.getMessage());});}
    }).start();
  }
  private void copyAssets(String path, File dest)throws IOException{
    AssetManager a=getAssets();String[] names=a.list(path);
    if(names!=null&&names.length>0){
      if(!dest.isDirectory()&&!dest.mkdirs())throw new IOException("Cannot stage mod folder");
      for(String name:names)copyAssets(path+"/"+name,new File(dest,name));
    }else{
      if(dest.exists())return;
      try(InputStream in=a.open(path); OutputStream out=new FileOutputStream(dest)){
        byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);
      }
    }
  }
}
