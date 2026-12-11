package org.tanzaiheart.gwed;
import java.io.File;
import org.libsdl.app.SDLActivity;
public final class GameActivity extends SDLActivity {
  @Override protected String[] getLibraries() { return new String[]{"SDL2","main"}; }
  @Override protected String[] getArguments() {
    return new String[]{new File(getFilesDir(),"gwed.sfc").getAbsolutePath()};
  }
}
